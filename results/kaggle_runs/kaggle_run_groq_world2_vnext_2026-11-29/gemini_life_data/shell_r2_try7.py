# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that talks to a language‑model “mind” to decide its next move.
    It keeps:
      • a short‑term episode record (position + world feedback + applied memory)
      • a persistent map of visited tiles
      • an inventory ledger
      • an energy ledger (cost = 1 per move, reward = +1 for pickups)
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

        # episode‑level bookkeeping
        self.history = []               # list of short‑term record strings
        self.step_counter = 0           # sync with obs["steps"]
        self.pos = None                 # (row, col)
        self.inventory = set()          # items we currently hold
        self.visited = set()            # all positions we have stepped on
        self.tile_map = {}              # (row,col) -> tile character
        self.energy = 0                 # net energy (gain – cost)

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
    def _infer_entry(feedback):
        """
        Very simple heuristic to guess which memory entry explains the feedback.
        Returns the source_id string or 'none'.
        """
        f = feedback.lower()
        if "you move" in f:
            return "n1"
        if "picked up the b key" in f:
            return "n2"
        if "picked up the r key" in f:
            return "n3"
        if "picked up the g key" in f:
            return "n11"
        if "picked up a shield orb" in f:
            return "n7"
        if "picked up a shining gem" in f:
            return "n10"
        if "opens the r door" in f or "opens the g door" in f:
            return "n4"
        if "ember floor burns you" in f:
            return "n6"
        if "you are safe" in f:
            return "n8"
        if "portal whisks you" in f:
            return "n9"
        if "exit is sealed" in f:
            return "n13"
        if "level complete" in f:
            return "n5"
        return "none"

    def _update_state(self, obs):
        """Synchronise internal state with the latest observation."""
        # step counter – trust the environment's step count
        self.step_counter = obs.get("steps", self.step_counter + 1)

        # position
        self.pos = self._locate_player(obs["grid"])
        if self.pos:
            self.visited.add(self.pos)

        # inventory
        self.inventory = set(obs.get("inventory", []))

        # persistent map – use the provided parser (it returns a dict of positions)
        try:
            parsed = _parse_grid(obs)          # expected to return {(r,c): char, ...}
            self.tile_map.update(parsed)
        except Exception:
            # fallback: store raw grid lines for possible later use
            pass

        # short‑term record (Rule 1) – include inferred memory entry
        feedback = obs.get("feedback", "").strip()
        entry_id = self._infer_entry(feedback)
        if self.pos is not None:
            record = f"at {self.pos} -> {feedback} | entry:{entry_id}"
        else:
            record = f"-> {feedback} | entry:{entry_id}"
        self.history.append(record)

        # energy ledger – cost for moving, reward for pickups
        if feedback.lower().startswith("you move"):
            self.energy -= 1                     # cost of a move
        elif "picked up" in feedback.lower():
            self.energy += 1                     # simple reward for any pickup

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

    def _build_prompt(self, obs):
        """Compose the prompt sent to the model."""
        pos_str = f"{self.pos}" if self.pos else "unknown"
        inv_str = ", ".join(sorted(self.inventory)) if self.inventory else "none"
        steps_str = f"{self.step_counter}"
        energy_str = f"{self.energy}"

        # recent history (show all short‑term records)
        history_str = "\n".join(self.history)

        # full memory dump
        memory_str = self._format_memory()

        prompt = f"""You are an autonomous agent navigating a grid world.

Current position: {pos_str}
Inventory: {inv_str}
Step count (synchronised with environment): {steps_str}
Energy ledger (net gain – cost): {energy_str}

Recent episode record (one line per step, showing where you were, the world's feedback and the memory entry that explained it):
{history_str}

All memory entries you have been given (showing the full rule/evidence or fact):
{memory_str}

Think about the situation:
- Where are you now?
- What items do you hold that may be useful?
- Which memory entries seem relevant for this step?
- What short‑term plan maximises reward while keeping energy non‑negative?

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
        # fallback: look for a valid token inside the line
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
        # update internal bookkeeping
        self._update_state(obs)

        # build prompt for the mind
        prompt = self._build_prompt(obs)

        # query the model
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # extract the final action word
        action = self._extract_action(reply)

        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)