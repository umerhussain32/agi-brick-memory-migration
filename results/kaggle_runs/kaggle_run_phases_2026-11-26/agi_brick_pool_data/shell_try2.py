# shell_v2.py
# ------------------------------------------------------------
# Agent that talks to a language model to decide actions in a
# grid‑world.  It keeps a short‑term episode record, shows the
# migrated memory entries, and asks the model to think before
# outputting a single action word (up/down/left/right/wait).
# ------------------------------------------------------------

import re
import json
import collections
from agents import _parse_grid


class Agent:
    """Core agent that queries a language model for each step."""

    # -----------------------------------------------------------------
    # Construction
    # -----------------------------------------------------------------
    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict containing a key \"entries\" with a list of memory dicts
        """
        self.model_fn = model_fn
        self.memory = memory or {"entries": []}
        self.history = []          # short‑term episode log
        self.model_calls = 0
        self.position = (0, 0)     # will be updated on first act

    # -----------------------------------------------------------------
    # Helper: format the short‑term record
    # -----------------------------------------------------------------
    def _format_history(self):
        if not self.history:
            return "(no steps yet)"
        return "\n".join(self.history)

    # -----------------------------------------------------------------
    # Helper: format the migrated memory entries
    # -----------------------------------------------------------------
    def _format_memory(self):
        lines = []
        for entry in self.memory.get("entries", []):
            # show rule and its evidence together
            rule = entry.get("rule") or entry.get("text") or ""
            evidence = entry.get("evidence_quote") or ""
            if rule and evidence:
                lines.append(f"- {rule} {evidence}")
            elif rule:
                lines.append(f"- {rule}")
        return "\n".join(lines) if lines else "(no memory entries)"

    # -----------------------------------------------------------------
    # Core: decide an action
    # -----------------------------------------------------------------
    def act(self, obs):
        """
        obs : dict with keys
              - \"grid\" (text map, @ marks you)
              - \"inventory\" (list of strings)
              - \"steps\" (int)
              - \"feedback\" (last world answer)
        Returns one of: up, down, left, right, wait
        """
        # -----------------------------------------------------------------
        # 1. Parse the grid to know where we are
        # -----------------------------------------------------------------
        try:
            parsed = _parse_grid(obs)          # expected to be a dict
        except Exception:
            parsed = {}
        # robust fallback – the previous position is kept if parsing fails
        self.position = parsed.get("you") or parsed.get("player") or self.position

        # -----------------------------------------------------------------
        # 2. Record this step (position + world feedback)
        # -----------------------------------------------------------------
        feedback = obs.get("feedback", "").strip()
        self.history.append(f"at {self.position} -> {feedback}")

        # -----------------------------------------------------------------
        # 3. Build the prompt for the language model
        # -----------------------------------------------------------------
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        prompt_parts = [
            "You are navigating a grid‑world. Answer the question at the end with a single action word (up/down/left/right/wait) on its own line.",
            "",
            f"Current position: {self.position}",
            f"Steps taken so far: {steps}",
            f"Inventory: {', '.join(inventory) if inventory else '(empty)'}",
            "",
            "Recent world feedback:",
            feedback,
            "",
            "Short‑term episode record (most recent first):",
            self._format_history(),
            "",
            "Relevant memory entries (rules with their evidence):",
            self._format_memory(),
            "",
            "Think about where you are, what you hold, which rules apply now, and devise a short plan.",
            "End your reply with exactly one action word on the final line, alone."
        ]

        prompt = "\n".join(prompt_parts)

        # -----------------------------------------------------------------
        # 4. Query the model
        # -----------------------------------------------------------------
        self.model_calls += 1
        raw_reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # -----------------------------------------------------------------
        # 5. Extract the last line that is a valid action word
        # -----------------------------------------------------------------
        allowed = {"up", "down", "left", "right", "wait"}
        action = "wait"  # safe default
        for line in reversed(raw_reply.strip().splitlines()):
            word = line.strip().lower()
            if word in allowed:
                action = word
                break

        return action


# ------------------------------------------------------------
def create_agent(model_fn, memory):
    """Factory function required by the evaluation harness."""
    return Agent(model_fn, memory)