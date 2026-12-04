# shell_v2.py
# -*- coding: utf-8 -*-

import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    An agent that talks to a language‑model “mind”.  On every step it builds a prompt
    containing:
      * current location, inventory and step count,
      * a short‑term record of the episode (position + world feedback),
      * the full migrated memory (rules + evidence).
    The mind is asked to think and finally output a single action word
    (up, down, left, right, wait) on the last line.
    """

    ACTIONS = {"up", "down", "left", "right", "wait"}

    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict – the migrated memory (contains a key "entries")
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # episode‑specific state
        self.record = []                 # list of short‑term history strings
        self.step_counter = 0           # how many act() calls have been made
        self.last_position = None       # (x, y) of the previous observation

    # --------------------------------------------------------------------- #
    # Helper methods
    # --------------------------------------------------------------------- #
    def _update_record(self, feedback):
        """Append a line describing where we were and what the world said."""
        if self.last_position is not None:
            line = f"at {self.last_position} -> {feedback}"
            self.record.append(line)

    def _format_memory(self):
        """Return a string with all memory entries (rule + evidence)."""
        lines = []
        for entry in self.memory.get("entries", []):
            # Prefer rule/evidence if present, otherwise fall back to generic text
            if "rule" in entry and "evidence_quote" in entry:
                lines.append(f"- Rule: {entry['rule']}  Evidence: {entry['evidence_quote']}")
            elif "text" in entry:
                lines.append(f"- {entry['text']}")
        return "\n".join(lines)

    def _build_prompt(self, position, inventory):
        """Compose the prompt sent to the model."""
        # basic situational description
        prompt_parts = [
            f"You are currently at position {position}.",
            f"Inventory: {', '.join(inventory) if inventory else 'empty'}.",
            f"Step count in this episode: {self.step_counter}.",
            "",
            "Recent history (position -> world feedback):",
        ]

        # short‑term record (most recent first, limited to keep prompt short)
        recent = self.record[-10:]  # keep at most last 10 entries
        if recent:
            prompt_parts.extend(recent)
        else:
            prompt_parts.append("(no history yet)")

        prompt_parts.append("")
        prompt_parts.append("Memory entries (full rule and evidence):")
        prompt_parts.append(self._format_memory())
        prompt_parts.append("")
        prompt_parts.append(
            "Think about where you are, what you hold, which memory entries are relevant now, "
            "and decide your next move. Respond with a single action word (up, down, left, "
            "right, wait) on the last line, and nothing else on that line."
        )
        return "\n".join(prompt_parts)

    def _extract_action(self, response):
        """Return the last line that is a valid action word, or 'wait' as fallback."""
        lines = [ln.strip() for ln in response.splitlines() if ln.strip()]
        if not lines:
            return "wait"
        # scan from the end backwards for a valid action
        for line in reversed(lines):
            low = line.lower()
            if low in self.ACTIONS:
                return low
        # fallback
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Given the current observation, decide on an action.

        obs is a dict with keys:
            - "grid": textual map (unused directly, we rely on _parse_grid)
            - "inventory": list of strings
            - "steps": int (total steps taken so far, can be ignored)
            - "feedback": the world's answer to the previous action
        """
        # -----------------------------------------------------------------
        # 1. Update short‑term record with the feedback from the previous step
        # -----------------------------------------------------------------
        self._update_record(obs.get("feedback", ""))

        # -----------------------------------------------------------------
        # 2. Parse the grid to obtain the current position
        # -----------------------------------------------------------------
        parsed = _parse_grid(obs)               # expected to return a dict
        # The exact shape of the returned dict is not defined; we look for a key
        # that holds the player's coordinates.  Common conventions are 'you' or
        # 'player'.
        position = parsed.get("you") or parsed.get("player") or (0, 0)

        # -----------------------------------------------------------------
        # 3. Gather current inventory and step count
        # -----------------------------------------------------------------
        inventory = obs.get("inventory", [])
        self.step_counter += 1

        # -----------------------------------------------------------------
        # 4. Build the prompt and query the model
        # -----------------------------------------------------------------
        prompt = self._build_prompt(position, inventory)
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # -----------------------------------------------------------------
        # 5. Extract the action word from the model's reply
        # -----------------------------------------------------------------
        action = self._extract_action(response)

        # -----------------------------------------------------------------
        # 6. Store current position for the next call's record
        # -----------------------------------------------------------------
        self.last_position = position

        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)