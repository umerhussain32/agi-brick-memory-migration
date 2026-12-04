# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that talks to a language‑model “mind” to decide its next move.
    It keeps:
      • a short‑term episode record (one line per step: position + world feedback)
      • a persistent map of visited tiles
      • an inventory ledger
      • a counter of model calls
      • a step counter synchronised with the environment
    """

    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict with a key "entries" containing the migrated memory entries
        """
        self.model_fn = model_fn
        self.memory = memory

        # bookkeeping
        self.model_calls = 0
        self.history = []          # short‑term record strings
        self.step_counter = 0      # sync with obs["steps"]
        self.pos = None            # (row, col)
        self.inventory = set()     # items currently held
        self.visited = set()       # set of positions we have stepped on
        self.energy = 0            # net energy ledger (gain – cost)

    # --------------------------------------------------------------------- #
    # Helper utilities
    # --------------------------------------------------------------------- #
    @staticmethod
    def _locate_player(grid_text):
        """Fallback: find '@' in the raw grid text."""
        for r, line in enumerate(grid_text.splitlines()):
            c = line.find('@')
            if c != -1:
                return (r, c)
        return None

    def _update_state(self, obs):
        """Synchronise internal state with the latest observation."""
        # step counter – trust the environment value if present
        self.step_counter = obs.get("steps", self.step_counter)

        # position – try the provided parser first, fall back to raw scan
        parsed = _parse_grid(obs)
        if isinstance(parsed, dict) and "player" in parsed:
            self.pos = parsed["player"]
        else:
            self.pos = self._locate_player(obs.get("grid", ""))

        if self.pos is not None:
            self.visited.add(self.pos)

        # inventory – the environment already gives us a list of strings
        self.inventory = set(obs.get("inventory", []))

        # short‑term record (Rule 1)
        feedback = obs.get("feedback", "").strip()
        if self.pos is not None:
            record = f"at {self.pos} -> {feedback}"
        else:
            record = f"-> {feedback}"
        self.history.append(record)

    def _format_memory(self):
        """Return a string that shows every memory entry in full (Rule 2)."""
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
                # generic fallback – still show the whole entry
                lines.append(json.dumps(entry, ensure_ascii=False))
        return "\n".join(lines)

    def _build_prompt(self, obs):
        """Compose the prompt sent to the model (Rule 3)."""
        pos_str = f"{self.pos}" if self.pos else "unknown"
        inv_str = ", ".join(sorted(self.inventory)) if self.inventory else "none"
        steps_str = f"{self.step_counter}"

        # recent episode record – show every line we have stored
        history_str = "\n".join(self.history)

        # full memory dump – never hide entries
        memory_str = self._format_memory()

        prompt = f"""You are an autonomous agent navigating a grid world.

Current position: {pos_str}
Inventory: {inv_str}
Step count (synchronised with environment): {steps_str}

Recent episode record (one line per step, showing where you were and the world's feedback):
{history_str}

All memory entries you have been given (showing the full rule/evidence or fact):
{memory_str}

Think about the situation:
- Where are you now?
- What items do you hold that may be useful?
- Which memory entries seem relevant for this step?
- What is a safe and rewarding short‑term plan?

Now decide your next move. Write only the action word (up, down, left, right, or wait) on the last line of your reply, and nothing else after it."""
        return prompt

    def _extract_action(self, reply):
        """Return the last non‑empty line of the reply as the chosen action."""
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # fallback: look for a valid token inside the last line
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

        # simple energy ledger (cost = 1 per move, reward handling omitted)
        if action != "wait":
            self.energy -= 1

        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)