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
      • an energy ledger (cost = 1 per move, reward parsed from feedback)
      • a counter of model calls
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
        self.history = []                 # short‑term record strings
        self.step_counter = 0             # synced with obs["steps"]
        self.pos = None                   # (row, col)
        self.inventory = set()            # items currently held
        self.visited = set()              # all positions ever stepped on
        self.energy = 0                   # net energy (gain – cost)

    # --------------------------------------------------------------------- #
    # Helper utilities
    # --------------------------------------------------------------------- #
    @staticmethod
    def _locate_player(grid_text):
        """Return (row, col) of the '@' character in the raw grid text."""
        for r, line in enumerate(grid_text.splitlines()):
            c = line.find('@')
            if c != -1:
                return (r, c)
        return None

    def _match_memory_entry(self, feedback):
        """
        Very light‑weight heuristic: return the source_id of the first memory
        entry whose evidence (for notes) or text (for facts) appears in the
        feedback string. If none match, return 'no entry applies'.
        """
        fb = feedback.lower()
        for entry in self.memory.get("entries", []):
            src = entry.get("source_id", "unknown")
            typ = entry.get("type", "")
            if typ == "note":
                ev = entry.get("evidence_quote", "").lower()
                if ev and ev in fb:
                    return src
            elif typ == "fact":
                txt = entry.get("text", "").lower()
                if txt and txt in fb:
                    return src
        return "no entry applies"

    def _update_state(self, obs):
        """Synchronise internal state with the latest observation."""
        # step counter (environment may give the exact number)
        self.step_counter = obs.get("steps", self.step_counter + 1)

        # parse the whole observation with the provided helper (may give richer info)
        parsed = _parse_grid(obs) if callable(_parse_grid) else {}

        # position – try parsed info first, fall back to raw grid search
        if isinstance(parsed, dict) and "player" in parsed:
            self.pos = parsed["player"]
        else:
            self.pos = self._locate_player(obs.get("grid", ""))

        if self.pos:
            self.visited.add(self.pos)

        # inventory
        self.inventory = set(obs.get("inventory", []))

        # short‑term record (Rule 1) – include which memory entry (if any) the feedback
        # seems to correspond to.
        feedback = obs.get("feedback", "").strip()
        entry_id = self._match_memory_entry(feedback)
        if self.pos is not None:
            rec = f"step {self.step_counter}: at {self.pos} -> {feedback} | entry: {entry_id}"
        else:
            rec = f"step {self.step_counter}: -> {feedback} | entry: {entry_id}"
        self.history.append(rec)

        # very simple energy accounting: -1 per move, +1 for any “picked up” feedback
        if "picked up" in feedback.lower():
            self.energy += 1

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
                lines.append(json.dumps(entry, ensure_ascii=False))
        return "\n".join(lines)

    def _build_prompt(self, obs):
        """Compose the prompt sent to the model (Rule 3)."""
        pos_str = f"{self.pos}" if self.pos else "unknown"
        inv_str = ", ".join(sorted(self.inventory)) if self.inventory else "none"
        steps_str = f"{self.step_counter}"
        history_str = "\n".join(self.history)
        memory_str = self._format_memory()

        prompt = f"""You are an autonomous agent navigating a grid world.

Current position: {pos_str}
Inventory: {inv_str}
Step counter (synchronised with environment): {steps_str}
Energy ledger (net gain so far): {self.energy}

Episode record (one line per step, showing where you were, the world's feedback and the memory entry it relates to):
{history_str}

All memory entries you have been given (showing the full rule/evidence or fact):
{memory_str}

Think carefully about the situation:
- Where are you now?
- What items do you hold that may be useful?
- Which memory entries are relevant for this step?
- What short‑term plan maximises reward while keeping energy non‑negative?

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
        # keep internal state up‑to‑date
        self._update_state(obs)

        # build prompt for the mind
        prompt = self._build_prompt(obs)

        # query the model
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # extract the final action word
        action = self._extract_action(reply)

        # update energy ledger for the chosen move (cost = 1 per non‑wait move)
        if action != "wait":
            self.energy -= 1

        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)