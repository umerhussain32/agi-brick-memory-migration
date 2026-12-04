# shell_v2.py
# -*- coding: utf-8 -*-

import json
import re
import collections
from agents import _parse_grid


class Agent:
    """
    A lightweight reasoning wrapper around a language‑model mind.

    It keeps a short‑term episode record, shows the full migrated memory,
    and asks the model to think before issuing a single action word.
    """

    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict containing a list under the key "entries"
        """
        self.model_fn = model_fn
        self.memory = memory
        self.history = []          # short‑term record of this episode
        self.model_calls = 0       # how many times we called the model

    # --------------------------------------------------------------------- #
    # Helper methods
    # --------------------------------------------------------------------- #
    def _record_step(self, obs):
        """
        Record the current position and the world's feedback.
        The observation already reflects the result of the previous action.
        """
        parsed = _parse_grid(obs)          # expected to return a dict with player info
        # Fallback if _parse_grid does not provide a 'player' key
        pos = parsed.get("player", (None, None))
        feedback = obs.get("feedback", "")
        self.history.append(f"at {pos} -> {feedback}")

    def _format_memory(self):
        """
        Return a string that lists every memory entry in full.
        For rule entries we show rule + evidence; for fact entries we show the text.
        """
        lines = []
        for entry in self.memory.get("entries", []):
            src = entry.get("source_id", "unknown")
            if "rule" in entry:
                rule = entry["rule"]
                evidence = entry.get("evidence_quote", "")
                lines.append(f"{src}: {rule} Evidence: {evidence}")
            elif "text" in entry:
                lines.append(f"{src}: {entry['text']}")
            else:
                # generic fallback
                lines.append(f"{src}: {json.dumps(entry)}")
        return "\n".join(lines)

    def _build_prompt(self, obs):
        """
        Construct the prompt sent to the model.
        """
        # 1. short‑term record
        record_section = "\n".join(self.history) or "(no steps yet)"

        # 2. full memory
        memory_section = self._format_memory() or "(no memory entries)"

        # 3. current observation details
        grid = obs.get("grid", "")
        inventory = ", ".join(obs.get("inventory", []))
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "")

        # 4. position (derived from the grid)
        parsed = _parse_grid(obs)
        pos = parsed.get("player", (None, None))

        prompt = f"""Short‑term record:
{record_section}

Memory entries:
{memory_section}

Current situation:
- Position: {pos}
- Inventory: [{inventory}]
- Steps taken: {steps}
- Last feedback: {feedback}
- Grid view:
{grid}

Think about where you are, what you hold, which memory entries are relevant now,
and devise a short plan for the next move.
Finally, write the chosen action (one of: up, down, left, right, wait) on the last line
by itself, without any extra text.
"""
        return prompt

    def _extract_action(self, response):
        """
        The model's reply may contain several lines; the last non‑empty line
        should be the action word.
        """
        lines = [ln.strip() for ln in response.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # fallback if the model deviated
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide on an action given the latest observation.
        """
        # Record the result of the previous step (position + feedback)
        self._record_step(obs)

        # Build the prompt for the model
        prompt = self._build_prompt(obs)

        # Query the model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the final action word
        action = self._extract_action(response)

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)