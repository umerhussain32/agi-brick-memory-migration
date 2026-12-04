# shell_v2.py
# Agent that interacts with a grid‑world via a language model.
# It keeps a short‑term episode record, shows relevant memory entries,
# and asks the model to think before outputting a single action word.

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
        self.record = []          # list of short‑term lines: "at (x, y) -> feedback"
        self.position = None      # (x, y) tuple
        self.inventory = []       # list of strings
        self.step = 0

    def _locate_player(self, grid_text):
        """Find the '@' character in the textual grid."""
        lines = grid_text.splitlines()
        for y, line in enumerate(lines):
            x = line.find('@')
            if x != -1:
                return (x, y)
        return None

    def act(self, obs):
        """
        obs: dict with keys "grid", "inventory", "steps", "feedback"
        Returns one of: up, down, left, right, wait
        """
        # ------------------------------------------------------------------
        # 1. Update internal state from observation
        # ------------------------------------------------------------------
        grid = obs.get("grid", "")
        # Try the provided parser first; fall back to manual scan.
        try:
            parsed = _parse_grid(obs)
            self.position = parsed.get("player") or self._locate_player(grid)
        except Exception:
            self.position = self._locate_player(grid)

        self.inventory = list(obs.get("inventory", []))
        feedback = obs.get("feedback", "")
        self.record.append(f"at {self.position} -> {feedback}")
        self.step += 1

        # ------------------------------------------------------------------
        # 2. Build the prompt for the language model
        # ------------------------------------------------------------------
        prompt_lines = [
            "You are an autonomous agent navigating a grid world.",
            f"Current position: {self.position}",
            f"Inventory: {', '.join(self.inventory) if self.inventory else 'empty'}",
            f"Step count in this episode: {self.step}",
            "",
            "Short‑term episode record (position and world feedback):",
        ]

        # show the whole record, newest last; keep it reasonably short
        for line in self.record[-15:]:
            prompt_lines.append(line)

        prompt_lines.extend([
            "",
            "Relevant memory entries (rule together with its evidence):",
        ])

        for entry in self.memory.get("entries", []):
            rule = entry.get("rule")
            evidence = entry.get("evidence_quote")
            text = entry.get("text")
            if rule and evidence:
                prompt_lines.append(f"- {rule} Example: {evidence}")
            elif text:
                prompt_lines.append(f"- {text}")

        prompt_lines.extend([
            "",
            "Think about where you are, what you hold, which memories matter now,",
            "and a short plan for the next move.",
            "Finally, output exactly one action word (up, down, left, right, wait) on the last line.",
        ])

        prompt = "\n".join(prompt_lines)

        # ------------------------------------------------------------------
        # 3. Query the model
        # ------------------------------------------------------------------
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 4. Extract the final action word
        # ------------------------------------------------------------------
        action = None
        for line in reversed(response.strip().splitlines()):
            token = line.strip().lower()
            if token in {"up", "down", "left", "right", "wait"}:
                action = token
                break

        # fallback – take the last word of the whole response if needed
        if not action:
            words = response.strip().split()
            if words and words[-1].lower() in {"up", "down", "left", "right", "wait"}:
                action = words[-1].lower()

        # default safety
        if not action:
            action = "wait"

        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)