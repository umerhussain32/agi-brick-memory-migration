# shell_v2.py
# Agent that talks to a language model to decide actions in a grid world.
# It keeps a short‑term episode record and shows the provided memory entries
# (rule + evidence) in every prompt.

import json
import re
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that decides an action by prompting a language model.

    Parameters
    ----------
    model_fn : callable
        Function that takes a prompt string and keyword arguments
        (max_new_tokens, temperature) and returns the model's text reply.
    memory : dict
        The migrated memory dictionary (contains a list under the key "entries").
    """

    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        # episode‑long short‑term record: each element is a line like
        # "at (x, y) -> <world feedback>"
        self.history = []
        self.model_calls = 0

    # --------------------------------------------------------------------- #
    # Helper methods
    # --------------------------------------------------------------------- #
    def _current_position(self, obs):
        """Return (row, col) of the player using the provided _parse_grid."""
        parsed = _parse_grid(obs)          # expected to contain a 'player' entry
        # _parse_grid may return coordinates in any order; we assume (r, c)
        return parsed.get("player", (None, None))

    def _format_memory(self):
        """Return a string that lists all memory entries (rule + evidence)."""
        lines = []
        for entry in self.memory.get("entries", []):
            rule = entry.get("rule", "").strip()
            evidence = entry.get("evidence_quote", "").strip()
            if rule or evidence:
                lines.append(f"- {rule} Evidence: {evidence}")
        return "\n".join(lines) if lines else "No memory entries."

    def _build_prompt(self, obs, position):
        """Compose the prompt sent to the language model."""
        # basic state
        inventory = ", ".join(obs.get("inventory", [])) or "nothing"
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "")

        # short‑term record (all lines so far)
        short_term = "\n".join(self.history) if self.history else "No prior steps."

        # memory entries
        memory_text = self._format_memory()

        prompt = f"""You are an agent navigating a grid world.

Current position: ({position[0]}, {position[1]})
Inventory: {inventory}
Steps taken so far: {steps}
Latest feedback from the world: {feedback}

Short‑term episode record (your past positions and the world’s replies):
{short_term}

Relevant memory entries (rule together with the evidence that supports it):
{memory_text}

Think briefly about where you are, what you hold, which rules are relevant now,
and devise a short plan for the next move.  Finally, write only the action you
will take on the last line, using one of the words: up, down, left, right, wait.
"""
        return prompt

    def _extract_action(self, reply):
        """Take the last non‑empty line of the model reply as the action."""
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # fallback: search for a valid word anywhere in the reply
        for word in reversed(lines):
            w = word.lower()
            if w in {"up", "down", "left", "right", "wait"}:
                return w
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide the next action given the current observation.

        Parameters
        ----------
        obs : dict
            Observation dictionary with keys:
            - "grid": textual map (contains '@' for the player)
            - "inventory": list of item strings
            - "steps": integer step count
            - "feedback": string with the world’s last answer

        Returns
        -------
        action : str
            One of: up, down, left, right, wait
        """
        # 1. locate the player
        pos = self._current_position(obs)
        # 2. record this step (position + world feedback)
        feedback = obs.get("feedback", "")
        self.history.append(f"at ({pos[0]}, {pos[1]}) -> {feedback}")

        # 3. build the prompt
        prompt = self._build_prompt(obs, pos)

        # 4. query the language model
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # 5. extract the action
        action = self._extract_action(reply)
        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)