# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   dict containing a list under the key "entries"
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # episode‑specific state
        self.history = []               # short‑term record lines
        self.visited = set()            # positions we have been on
        self.position = None            # current (row, col)

    def _update_position(self, obs):
        """Extract our current position from the grid using _parse_grid."""
        parsed = _parse_grid(obs)               # expected to contain a 'you' key
        if isinstance(parsed, dict) and 'you' in parsed:
            self.position = parsed['you']
        else:
            # fallback: try to locate '@' manually
            grid = obs.get("grid", "")
            for r, line in enumerate(grid.splitlines()):
                c = line.find('@')
                if c != -1:
                    self.position = (r, c)
                    break
        if self.position is not None:
            self.visited.add(self.position)

    def _record_step(self, obs):
        """Add a short‑term record line for the current step."""
        feedback = obs.get("feedback", "").strip()
        pos = self.position if self.position is not None else "(?,?)"
        line = f"at {pos} -> {feedback}"
        self.history.append(line)

    def _format_memory(self):
        """Return a string with all memory entries (rule + evidence)."""
        parts = []
        for entry in self.memory.get("entries", []):
            rule = entry.get("rule", "").strip()
            evidence = entry.get("evidence_quote", "").strip()
            # show rule and evidence together, keep them whole
            combined = f"{rule} {evidence}".strip()
            if combined:
                parts.append(f"- {combined}")
        return "\n".join(parts)

    def act(self, obs):
        """
        Decide on an action given the current observation.
        Returns one of: up, down, left, right, wait
        """
        # 1. update internal position info
        self._update_position(obs)

        # 2. record what the world just said
        self._record_step(obs)

        # 3. build the prompt
        prompt_parts = []

        # short‑term record
        prompt_parts.append("Short‑term record:")
        for line in self.history:
            prompt_parts.append(line)

        # current observation
        prompt_parts.append("\nCurrent observation:")
        prompt_parts.append(f"Grid:\n{obs.get('grid', '')}")
        prompt_parts.append(f"Inventory: {', '.join(obs.get('inventory', []))}")
        prompt_parts.append(f"Steps taken: {obs.get('steps')}")
        prompt_parts.append(f"Feedback: {obs.get('feedback', '')}")

        # memory entries
        prompt_parts.append("\nMemory entries:")
        prompt_parts.append(self._format_memory())

        # thinking instructions
        prompt_parts.append("\nThink about where you are, what you hold,")
        prompt_parts.append("which memory entries are relevant now, and devise a short plan.")
        prompt_parts.append("Finally, output the chosen action as a single word on the last line.")

        prompt = "\n".join(prompt_parts)

        # 4. query the model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # 5. extract the last non‑empty line as the action
        lines = [ln.strip() for ln in response.splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # fallback: search for a valid action anywhere in the reply
        for word in reversed(lines):
            w = word.lower()
            if w in {"up", "down", "left", "right", "wait"}:
                return w
        return "wait"


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)