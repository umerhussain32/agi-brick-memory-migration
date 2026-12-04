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
      • a persistent map of visited tiles
      • an inventory ledger
      • an energy ledger (cost = 1 per move, reward parsed from feedback)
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
        self.history = []               # short‑term record strings
        self.step_counter = 0           # synced with obs["steps"]
        self.pos = None                 # (row, col)
        self.inventory = set()          # items we currently hold
        self.visited = set()            # positions we have stepped on
        self.grid_map = {}              # {(r,c): char}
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

    def _update_map(self, obs):
        """Persistently store every tile we have seen."""
        # _parse_grid expects the whole observation dict and returns a dict
        # mapping (row, col) -> tile character.  If the function ever changes,
        # we fall back to a simple manual parse.
        try:
            parsed = _parse_grid(obs)          # expected: {(r,c): ch}
            if isinstance(parsed, dict):
                self.grid_map.update(parsed)
                return
        except Exception:
            pass

        # manual fallback
        for r, line in enumerate(obs["grid"].splitlines()):
            for c, ch in enumerate(line):
                self.grid_map[(r, c)] = ch

    def _parse_feedback_reward(self, feedback):
        """
        Very light‑weight reward extraction:
          – picking up a key, shield, gem, etc. → +1
          – opening a door, reaching exit → +2
          – dying → -10 (handled elsewhere)
        """
        reward = 0
        if any(word in feedback.lower() for word in ["picked up", "collect", "grab"]):
            reward += 1
        if "opens the" in feedback.lower():
            reward += 1
        if "level complete" in feedback.lower():
            reward += 2
        return reward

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

        # map
        self._update_map(obs)

        # energy (cost of moving is accounted later, reward now)
        feedback = obs.get("feedback", "").strip()
        self.energy += self._parse_feedback_reward(feedback)

        # short‑term record (Rule 1)
        entry_note = "no entry applies"
        record = f"at {self.pos} -> {feedback} | entry: {entry_note}"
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

    def _build_prompt(self, obs):
        """Compose the prompt sent to the model."""
        pos_str = f"{self.pos}" if self.pos else "unknown"
        inv_str = ", ".join(sorted(self.inventory)) if self.inventory else "none"
        steps_str = f"{self.step_counter}"
        energy_str = f"{self.energy}"

        history_str = "\n".join(self.history)
        memory_str = self._format_memory()

        prompt = f"""You are an autonomous agent navigating a grid world.

Current position: {pos_str}
Inventory: {inv_str}
Step count (synchronised with environment): {steps_str}
Energy ledger (net gain‑loss): {energy_str}

Recent episode record (one line per step, showing where you were, the world's feedback and which memory entry you acted on):
{history_str}

All memory entries you have been given (showing the full rule/evidence or fact):
{memory_str}

Think about the situation:
- Where are you now?
- What items do you hold that may be useful?
- Which memory entries seem relevant for this step?
- What is a safe and rewarding short‑term plan?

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
        # update internal state first
        self._update_state(obs)

        # build prompt for the mind
        prompt = self._build_prompt(obs)

        # query the model
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # extract the final action word
        action = self._extract_action(reply)

        # simple energy ledger: moving costs 1, waiting costs 0
        if action != "wait":
            self.energy -= 1

        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)