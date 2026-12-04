# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that talks to a language‑model “mind” to decide its next move.
    It keeps:
      • a short‑term episode record (one line per step showing position and
        the world's feedback, plus which memory entry was relevant);
      • a persistent map of visited tiles, known walls and doors;
      • an inventory ledger;
      • a step counter synchronised with the environment;
      • a counter of how many times the model was called.
    """

    # --------------------------------------------------------------------- #
    # Construction
    # --------------------------------------------------------------------- #
    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict with a key "entries" containing the migrated memory entries
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # episode‑level bookkeeping
        self.history = []               # short‑term record strings
        self.step_counter = 0           # sync with obs["steps"]
        self.pos = None                 # (row, col)
        self.inventory = set()          # items we currently hold
        self.visited = set()            # all positions we have stepped on
        self.known_walls = set()        # positions known to be walls
        self.known_doors = {}           # (r,c) -> required key letter
        self.energy = 0                 # net energy ledger (cost – gain)

    # --------------------------------------------------------------------- #
    # Helper utilities
    # --------------------------------------------------------------------- #
    @staticmethod
    def _locate_player(grid_text):
        """Return (row, col) of the '@' character in the grid text."""
        for r, line in enumerate(grid_text.splitlines()):
            c = line.find('@')
            if c != -1:
                return (r, c)
        return None

    @staticmethod
    def _detect_entry(feedback):
        """
        Very small heuristic that maps a feedback string to the source_id of the
        memory entry that explains it. Returns the id or 'none'.
        """
        f = feedback.lower()
        if "picked up the" in f and "key" in f:
            if "b key" in f:
                return "n2"
            if "r key" in f:
                return "n3"
            if "g key" in f:
                return "n11"
        if "opens the" in f and "door" in f:
            if "b key opens" in f:
                return "n4"
            if "g key opens" in f:
                return "n12"
        if "move." in f:
            return "n1"
        if "burns you" in f:
            return "n6"
        if "shield orb" in f and "picked up" in f:
            return "n7"
        if "shield orb" in f and "absorbs" in f:
            return "n8"
        if "portal" in f:
            return "n9"
        if "shining gem" in f:
            return "n10"
        if "level complete" in f:
            return "n5"
        if "sealed by a gem‑shaped lock" in f:
            return "n13"
        return "none"

    def _update_state(self, obs):
        """Synchronise internal state with the latest observation."""
        # step counter – the environment supplies the absolute step number
        self.step_counter = obs.get("steps", self.step_counter + 1)

        # position
        self.pos = self._locate_player(obs["grid"])
        if self.pos:
            self.visited.add(self.pos)

        # inventory
        self.inventory = set(obs.get("inventory", []))

        # parse the grid for static features (walls, doors, etc.)
        parsed = _parse_grid(obs)          # expected to return a dict
        self.known_walls.update(parsed.get("walls", set()))
        self.known_doors.update(parsed.get("doors", {}))

        # short‑term record (Rule 1) – include which memory entry applies
        feedback = obs.get("feedback", "").strip()
        entry_id = self._detect_entry(feedback)
        if self.pos is not None:
            record = f"at {self.pos} -> {feedback} | entry:{entry_id}"
        else:
            record = f"-> {feedback} | entry:{entry_id}"
        self.history.append(record)

    def _format_memory(self):
        """Return a string that shows every memory entry in full."""
        lines = []
        for entry in self.memory.get("entries", []):
            src = entry.get("source_id", "unknown")
            typ = entry.get("type", "unknown")
            if typ == "note":
                rule = entry.get("rule", "")
                evidence = entry.get("evidence_quote", "")
                lines.append(f"[{src}] NOTE: {rule} Evidence: \"{evidence}\"")
            elif typ == "fact":
                text = entry.get("text", "")
                lines.append(f"[{src}] FACT: {text}")
            else:
                lines.append(json.dumps(entry, ensure_ascii=False))
        return "\n".join(lines)

    def _bfs_next_step(self, targets):
        """
        Breadth‑first search from the current position to the nearest cell in
        `targets`. Returns the direction ('up','down','left','right') for the
        first step, or None if no path is found.
        """
        if not self.pos:
            return None
        rows = len(self.pos)  # dummy – actual dimensions are taken from the grid
        # Build a quick lookup for traversable cells
        walls = self.known_walls
        doors = self.known_doors
        have_shield = any("shield orb" in itm for itm in self.inventory)

        # BFS
        q = collections.deque()
        q.append((self.pos, []))
        visited = {self.pos}
        while q:
            (r, c), path = q.popleft()
            if (r, c) in targets:
                if not path:
                    return None
                # translate first step into a direction word
                dr, dc = path[0][0] - r, path[0][1] - c
                if dr == -1:
                    return "up"
                if dr == 1:
                    return "down"
                if dc == -1:
                    return "left"
                if dc == 1:
                    return "right"
            # explore neighbours
            for dr, dc, act in [(-1, 0, "up"), (1, 0, "down"),
                                (0, -1, "left"), (0, 1, "right")]:
                nr, nc = r + dr, c + dc
                nxt = (nr, nc)
                if nxt in visited:
                    continue
                # wall check
                if nxt in walls:
                    continue
                # ember floor check – treat as wall unless we have shield
                # (the parsed grid may expose ember cells; we treat them as walls)
                # For simplicity we rely on _parse_grid to include ember in walls
                # if we cannot cross.
                # door check
                if nxt in doors:
                    needed = doors[nxt]
                    if needed not in self.inventory:
                        continue          # cannot pass locked door
                visited.add(nxt)
                q.append((nxt, path + [nxt]))
        return None

    def _choose_goal(self, parsed):
        """
        Decide which cell we should head for this step.
        Priority:
          1. Exit (if reachable)
          2. Any key that opens a known locked door on the way to the exit
          3. Explore an adjacent unknown cell (fallback)
        Returns a set of target positions.
        """
        # 1. exit
        exit_pos = parsed.get("exit")
        if exit_pos:
            # try to reach it directly
            path = self._bfs_next_step({exit_pos})
            if path:
                return {exit_pos}
        # 2. keys needed for doors we know about
        needed_keys = set()
        for door_pos, key_letter in self.known_doors.items():
            if key_letter not in self.inventory:
                needed_keys.add(key_letter)
        # locate those keys on the map
        key_positions = {}
        for pos, letter in parsed.get("keys", {}).items():
            if letter in needed_keys:
                key_positions[pos] = letter
        if key_positions:
            # pick the closest needed key
            return set(key_positions.keys())
        # 3. fallback – any adjacent cell not known to be a wall
        r, c = self.pos
        candidates = set()
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nxt = (r+dr, c+dc)
            if nxt not in self.known_walls:
                candidates.add(nxt)
        return candidates

    def _build_prompt(self, obs):
        """Compose the prompt sent to the model."""
        # basic situation
        pos_str = f"{self.pos}" if self.pos else "unknown"
        inv_str = ", ".join(sorted(self.inventory)) if self.inventory else "none"
        steps_str = f"{self.step_counter}"

        # recent history (show all, short‑term)
        history_str = "\n".join(self.history)

        # full memory dump
        memory_str = self._format_memory()

        # simple map hint – show visited cells and known walls (compact)
        visited_str = ", ".join(str(p) for p in sorted(self.visited))
        walls_str = ", ".join(str(p) for p in sorted(self.known_walls))
        map_hint = f"Visited: {visited_str}\nKnown walls: {walls_str}"

        prompt = f"""You are an autonomous agent navigating a grid world.

Current position: {pos_str}
Inventory: {inv_str}
Step count (synchronised with environment): {steps_str}

Recent episode record (one line per step, showing where you were, the world's feedback and the memory entry used):
{history_str}

All memory entries you have been given (showing the full rule/evidence or fact):
{memory_str}

Map hint:
{map_hint}

Think about the situation:
- Where are you now?
- What items do you hold that may be useful?
- Which memory entries seem relevant for this step?
- What short‑term plan will keep you safe and move toward the exit?

Now decide your next move. Write only the action word (up, down, left, right, or wait) on the last line of your reply, and nothing else after it.
"""
        return prompt

    def _extract_action(self, reply):
        """Return the last non‑empty line of the reply as the chosen action."""
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # fallback: look for a valid token anywhere in the last line
        for word in ("up", "down", "left", "right", "wait"):
            if re.search(rf"\b{word}\b", candidate):
                return word
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide on an action given the latest observation.
        Calls the model function exactly once and returns one of:
        up / down / left / right / wait
        """
        # keep internal state up‑to‑date
        self._update_state(obs)

        # build prompt for the mind
        prompt = self._build_prompt(obs)

        # query the model
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # extract the final action word
        action = self._extract