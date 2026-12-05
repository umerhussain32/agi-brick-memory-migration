# shell_v2.py
# -*- coding: utf-8 -*-

import re
import json
import collections
from agents import _parse_grid  # provided by the environment


class Agent:
    """
    An agent that builds a prompt for a language model on every step.
    It keeps a short‑term record of the episode, shows relevant memory
    entries, and extracts a single action word from the model's reply.
    """

    ACTIONS = {"up", "down", "left", "right", "wait"}

    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   a dict that contains a list under the key "entries"
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # episode‑level bookkeeping
        self.history = []               # list of short‑term record strings
        self.step = 0
        self.position = None            # (row, col) tuple
        self.visited = set()            # cells we have stood on
        self.inventory = []             # plain strings like "b", "shield orb", ...

    # ------------------------------------------------------------------ #
    # Helper methods
    # ------------------------------------------------------------------ #
    def _update_state(self, obs):
        """Extract position, inventory and update visited set."""
        parsed = _parse_grid(obs)               # expected to return a dict
        # The exact keys depend on the implementation of _parse_grid.
        # We fall back gracefully if they are missing.
        self.position = parsed.get("player") or self.position
        if self.position:
            self.visited.add(self.position)

        # inventory is given directly in the observation
        self.inventory = list(obs.get("inventory", []))

    def _short_term_record(self):
        """Return the short‑term record as a single string."""
        if not self.history:
            return "No previous steps."
        return "\n".join(self.history)

    def _memory_section(self):
        """Render all memory entries (rule + evidence) for the prompt."""
        entries = self.memory.get("entries", [])
        lines = []
        for e in entries:
            rule = e.get("rule", "").strip()
            evidence = e.get("evidence_quote", "").strip()
            if rule or evidence:
                lines.append(f"- Rule: {rule} Evidence: {evidence}")
        return "\n".join(lines) if lines else "No memory entries."

    def _build_prompt(self, obs):
        """Compose the prompt that will be sent to the language model."""
        # basic situational description
        pos_str = f"{self.position}" if self.position else "unknown"
        inv_str = ", ".join(self.inventory) if self.inventory else "nothing"
        steps_str = f"{self.step} step{'s' if self.step != 1 else ''}"
        visited_str = f"{len(self.visited)} distinct cell{'s' if len(self.visited) != 1 else ''}"

        situational = (
            f"You are at {pos_str} holding [{inv_str}].\n"
            f"You have taken {steps_str} and visited {visited_str}.\n"
        )

        # short‑term record
        record = "Recent history (your position → world feedback):\n"
        record += self._short_term_record() + "\n"

        # memory entries
        memory = "Relevant knowledge you have learned:\n"
        memory += self._memory_section() + "\n"

        # instruction for the model
        instruction = (
            "Think about where you are, what you hold, which rules apply now, "
            "and decide on a single move.\n"
            "Answer with a brief plan (optional) and end the reply with exactly one "
            "action word on the last line. The allowed actions are: up, down, left, right, wait.\n"
        )

        prompt = "\n".join([situational, record, memory, instruction])
        return prompt

    def _extract_action(self, reply):
        """Take the last non‑empty line of the reply as the action."""
        lines = [ln.strip() for ln in reply.splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        # keep only the first word if the line contains extra text
        candidate = candidate.split()[0]
        return candidate if candidate in self.ACTIONS else "wait"

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def act(self, obs):
        """
        Decide on an action given the current observation.
        Returns one of: up, down, left, right, wait
        """
        self.step += 1
        self._update_state(obs)

        # record this step (position + world feedback)
        feedback = obs.get("feedback", "").strip()
        pos = self.position if self.position else "(unknown)"
        self.history.append(f"at {pos} -> {feedback}")

        # build prompt and query the model
        prompt = self._build_prompt(obs)
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        action = self._extract_action(reply)
        return action


def create_agent(model_fn, memory):
    """Factory function required by the evaluation harness."""
    return Agent(model_fn, memory)