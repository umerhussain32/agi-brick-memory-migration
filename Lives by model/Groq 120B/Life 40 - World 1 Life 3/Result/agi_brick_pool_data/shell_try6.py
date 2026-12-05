# shell_v2.py
# -*- coding: utf-8 -*-

import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    A lightweight agent that builds a prompt from the current observation,
    a short‑term episode record and the supplied memory, then asks the
    language model for a single action word (up/down/left/right/wait).
    """

    def __init__(self, model_fn, memory):
        """
        Parameters
        ----------
        model_fn : callable
            Callable that takes (prompt:str, max_new_tokens:int, temperature:float)
            and returns the model's raw text reply.
        memory : dict
            The migrated memory dictionary (contains a key "entries" with a list of
            note/fact objects).
        """
        self.model_fn = model_fn
        self.memory = memory
        # short‑term episode log – list of strings like
        # "at (2,3) -> You move."
        self.history = []
        self.model_calls = 0

    # --------------------------------------------------------------------- #
    # Helper methods
    # --------------------------------------------------------------------- #
    def _current_position(self, obs):
        """
        Extract the agent's current (row, col) position from the observation.
        The helper _parse_grid is assumed to return a dict with a key 'you'
        mapping to a (row, col) tuple.
        """
        parsed = _parse_grid(obs)
        # Defensive: if the helper does not provide 'you', fall back to scanning.
        if isinstance(parsed, dict) and 'you' in parsed:
            return parsed['you']
        # Fallback: locate '@' in the raw grid text.
        grid_text = obs.get("grid", "")
        for r, line in enumerate(grid_text.splitlines()):
            c = line.find('@')
            if c != -1:
                return (r, c)
        # Unknown position – return a sentinel.
        return (-1, -1)

    def _format_memory(self):
        """
        Return a string containing all memory entries.  Each entry is shown
        with its rule and the supporting evidence (the full quote).
        """
        lines = []
        for entry in self.memory.get("entries", []):
            # Only keep notes that have a rule and evidence.
            rule = entry.get("rule")
            evidence = entry.get("evidence_quote")
            if rule and evidence:
                lines.append(f"Rule: {rule}\nEvidence: {evidence}")
        return "\n\n".join(lines)

    def _build_prompt(self, obs):
        """
        Construct the prompt sent to the language model.
        """
        pos = self._current_position(obs)
        # short‑term record (most recent 20 lines to keep prompt short)
        recent_history = "\n".join(self.history[-20:])

        # current observation details
        inventory = ", ".join(obs.get("inventory", [])) or "nothing"
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "")

        # memory dump
        memory_text = self._format_memory()

        prompt = f"""You are an explorer in a grid world.

Current position: {pos}
Inventory: {inventory}
Steps taken so far: {steps}
Last world feedback: {feedback}

Short‑term episode record (most recent):
{recent_history if recent_history else "(none)"}

Relevant memory entries:
{memory_text if memory_text else "(no memory entries)"}

Think about where you are, what you hold, which memory rules apply now,
and decide on a single next move.  End your reply with exactly one
action word on the final line (up, down, left, right or wait)."""

        return prompt

    def _extract_action(self, reply):
        """
        Return the last standalone action word from the model reply.
        """
        # Split into lines, strip whitespace, filter empty.
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        # Scan from the end looking for a valid action word.
        valid = {"up", "down", "left", "right", "wait"}
        for line in reversed(lines):
            word = line.lower()
            if word in valid:
                return word
        # Fallback: try to find any word in the reply that matches.
        for word in re.findall(r"\b(up|down|left|right|wait)\b", reply, flags=re.I):
            return word.lower()
        # If nothing found, default to wait (safe fallback).
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide on an action given the latest observation.

        Parameters
        ----------
        obs : dict
            Observation containing keys "grid", "inventory", "steps", "feedback".

        Returns
        -------
        action : str
            One of "up", "down", "left", "right", "wait".
        """
        # Record the current step (position + world feedback)
        pos = self._current_position(obs)
        feedback = obs.get("feedback", "")
        self.history.append(f"at {pos} -> {feedback}")

        # Build prompt and query the model
        prompt = self._build_prompt(obs)
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the final action word
        action = self._extract_action(reply)
        return action


def create_agent(model_fn, memory):
    """
    Factory function required by the evaluation harness.
    """
    return Agent(model_fn, memory)