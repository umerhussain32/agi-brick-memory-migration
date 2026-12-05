# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that talks to a language‑model “mind” to decide its next move.
    It keeps:
      • a short‑term episode record (one line per step)
      • a persistent map of visited tiles and known walls
      • an inventory ledger
      • an energy ledger (cost = 1 per move)
      • a counter of model calls
    """

    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict with a key "entries" containing the migrated memory entries
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # episode bookkeeping
        self.history = []               # short‑term record strings
        self.step_counter = 0           # sync with obs["steps"]
        self.pos = None                 # (row, col)
        self.inventory = set()          # items currently held
        self.visited = set()            # all positions we have stepped on
        self.walls = set()              # positions known to be walls
        self.energy = 0                 # net energy (gain – cost)

        # build a quick lookup: evidence quote → source_id (for notes)
        self._evidence_to_id = {}
        for entry in self.memory.get("entries", []):
            if entry.get("type") == "note":
                ev = entry.get("evidence_quote", "").strip()
                if ev:
                    self._evidence_to_id[ev] = entry.get("source_id", "unknown")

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

    def _update_state(self, obs):
        """Synchronise internal state with the latest observation."""
        # step counter – trust the environment value if present
        self.step_counter = obs.get("steps", self.step_counter + 1)

        # position
        self.pos = self._locate_player(obs["grid"])
        if self.pos:
            self.visited.add(self.pos)

        # inventory
        self.inventory = set(obs.get("inventory", []))

        # parse feedback for walls, keys, doors, gems, exit, death, etc.
        feedback = obs.get("feedback", "").strip()
        # wall detection
        if re.search(r"\bwall blocks?\b", feedback, re.I):
            # the wall is in the direction we just tried – infer its position
            # we keep a simple heuristic: the wall is adjacent in the last action direction
            # (the model will decide the direction; we store it later when we know the action)
            pass  # actual wall position will be recorded after we know the action

        # record the step – we will later append the memory‑entry tag
        entry_id = self._detect_relevant_entry(feedback)
        tag = f"(entry {entry_id})" if entry_id else "(no entry applies)"
        if self.pos is not None:
            record = f"at {self.pos} -> {feedback} {tag}"
        else:
            record = f"-> {feedback} {tag}"
        self.history.append(record)

    def _detect_relevant_entry(self, feedback):
        """Return a source_id whose evidence matches the feedback, or None."""
        # exact match against known evidence quotes
        return self._evidence_to_id.get(feedback)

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

    def _format_map(self):
        """Return a compact textual map of visited cells and known walls."""
        if not self.visited:
            return "none"
        visited_str = ", ".join(sorted(f"({r},{c})" for r, c in self.visited))
        walls_str = ", ".join(sorted(f"({r},{c})" for r, c in self.walls)) if self.walls else "none"
        return f"Visited: {visited_str}\nWalls: {walls_str}"

    def _build_prompt(self, obs):
        """Compose the prompt sent to the model."""
        pos_str = f"{self.pos}" if self.pos else "unknown"
        inv_str = ", ".join(sorted(self.inventory)) if self.inventory else "none"
        steps_str = f"{self.step_counter}"
        energy_str = f"{self.energy}"
        history_str = "\n".join(self.history[-20:])  # last 20 lines are enough
        memory_str = self._format_memory()
        map_str = self._format_map()

        prompt = f"""You are an autonomous agent navigating a grid world.

Current position: {pos_str}
Inventory: {inv_str}
Step count (synchronised with environment): {steps_str}
Energy ledger (net gain – cost): {energy_str}

Map knowledge:
{map_str}

Recent episode record (one line per step, showing where you were, the world's feedback, and which memory entry (if any) applies):
{history_str}

All memory entries you have been given (showing the full rule/evidence or fact):
{memory_str}

Think about the situation:
- Where are you now?
- What items do you hold that may be useful?
- Which memory entries seem relevant for this step?
- Considering visited cells, known walls and your energy, what is a safe short‑term plan?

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
        # fallback: search for a valid token in the last line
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
        action = self._extract_action(reply)

        # simple energy ledger (cost = 1 per move, reward = 0)
        if action != "wait":
            self.energy -= 1

        # if the last feedback indicated a wall, record its position now
        last_feedback = obs.get("feedback", "").strip()
        if re.search(r"\bwall blocks?\b", last_feedback, re.I):
            # infer wall position from the attempted direction
            drc = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
            delta = drc.get(action)
            if delta and self.pos:
                wall_pos = (self.pos[0] + delta[0], self.pos[1] + delta[1])
                self.walls.add(wall_pos)

        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)