# shell_v2.py
# ------------------------------------------------------------
# Agent that interacts with a gridworld via a language model.
# ------------------------------------------------------------
# Allowed imports only: re, json, collections, and _parse_grid
# ------------------------------------------------------------

import re
import json
from collections import deque
from agents import _parse_grid  # provided by the environment


class Agent:
    """
    An agent that builds a short‑term timeline, consults the supplied
    memory, and asks a language model for a single action each turn.
    """

    def __init__(self, model_fn, memory):
        """
        Store the model function and the long‑term memory.
        Initialise the episode timeline and a counter for model calls.
        """
        self.model_fn = model_fn
        self.memory = memory                     # dict with a key "entries"
        self.timeline = []                       # list of short‑term records
        self.model_calls = 0                     # how many times we called the model

    # -----------------------------------------------------------------
    # Helper: format the short‑term record for the prompt
    # -----------------------------------------------------------------
    def _format_timeline(self, max_entries=15):
        """
        Return a string containing the most recent timeline entries.
        Each entry is a short line: where we were and the world's feedback.
        """
        recent = self.timeline[-max_entries:]
        lines = ["Recent steps (most recent last):"]
        for i, entry in enumerate(recent, 1):
            lines.append(f"{i}. {entry}")
        return "\n".join(lines)

    # -----------------------------------------------------------------
    # Helper: format the long‑term memory for the prompt
    # -----------------------------------------------------------------
    def _format_memory(self):
        """
        Return a string that lists every memory entry in full
        (rule + evidence or fact text).
        """
        lines = ["Memory entries (full):"]
        for entry in self.memory.get("entries", []):
            if "rule" in entry:  # rule entry
                rule = entry.get("rule", "").strip()
                evidence = entry.get("evidence_quote", "").strip()
                lines.append(f"- Rule: {rule} Evidence: {evidence}")
            elif "text" in entry:  # fact entry
                text = entry.get("text", "").strip()
                lines.append(f"- Fact: {text}")
        return "\n".join(lines)

    # -----------------------------------------------------------------
    # Helper: build the prompt sent to the language model
    # -----------------------------------------------------------------
    def _build_prompt(self, obs):
        """
        Construct a prompt that contains:
          * recent short‑term timeline,
          * the whole memory,
          * the current observation (grid, inventory, steps, feedback),
          * a short instruction asking the model to think and then output
            exactly one action word on the final line.
        """
        # -----------------------------------------------------------------
        # 1. Parse the grid to obtain the player position.
        # -----------------------------------------------------------------
        parsed = _parse_grid(obs)               # expected to return a dict
        player_pos = parsed.get("player", ("?", "?"))
        # make a printable tuple
        pos_str = f"({player_pos[0]}, {player_pos[1]})"

        # -----------------------------------------------------------------
        # 2. Update the short‑term timeline with the latest feedback.
        # -----------------------------------------------------------------
        feedback = obs.get("feedback", "").strip()
        self.timeline.append(f"at {pos_str} -> {feedback}")

        # -----------------------------------------------------------------
        # 3. Assemble the prompt sections.
        # -----------------------------------------------------------------
        sections = [
            self._format_timeline(),
            "",
            self._format_memory(),
            "",
            "Current observation:",
            f"Grid:\n{obs.get('grid', '')}",
            f"Inventory: {', '.join(obs.get('inventory', [])) or '(empty)'}",
            f"Steps taken (according to environment): {obs.get('steps')}",
            f"Last feedback: {feedback}",
            "",
            "Think about where you are, what you hold, which memory entries are relevant,",
            "and devise a short plan for the next move.",
            "Finally, output exactly one action word (up, down, left, right, wait) on the",
            "last line by itself."
        ]

        return "\n".join(sections)

    # -----------------------------------------------------------------
    # Core method required by the interface
    # -----------------------------------------------------------------
    def act(self, obs):
        """
        Called each turn with the latest observation.
        Returns one of: up, down, left, right, wait.
        """
        # Build the prompt for the language model.
        prompt = self._build_prompt(obs)

        # Query the model.
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # -----------------------------------------------------------------
        # Extract the final action word.
        # -----------------------------------------------------------------
        allowed = {"up", "down", "left", "right", "wait"}
        # Scan lines from the bottom up until we find a valid action.
        for line in reversed(response.strip().splitlines()):
            word = line.strip().lower()
            if word in allowed:
                return word

        # Fallback – if nothing was recognised, stay still.
        return "wait"


# ------------------------------------------------------------
# Factory function required by the specification
# ------------------------------------------------------------
def create_agent(model_fn, memory):
    """
    Return a new Agent instance bound to the supplied model function
    and long‑term memory.
    """
    return Agent(model_fn, memory)