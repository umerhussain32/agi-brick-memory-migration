# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    An agent that decides actions by prompting a language model.
    It keeps a short‑term record of the episode, parses the grid,
    and includes the provided memory entries in every prompt.
    """

    def __init__(self, model_fn, memory):
        """
        model_fn:  callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:    a dict containing a list under the key "entries"
        """
        self.model_fn = model_fn
        self.memory = memory
        self.history = []               # short‑term record of this episode
        self.position = None            # (row, col) of the agent
        self.inventory = []             # list of item strings
        self.steps = 0                  # number of steps taken so far
        self.model_calls = 0            # how many times we called the model

    # ------------------------------------------------------------------ #
    # Helper methods
    # ------------------------------------------------------------------ #
    def _update_state(self, obs):
        """Update position, inventory and short‑term record from the observation."""
        parsed = _parse_grid(obs)               # expected to contain player position
        self.position = parsed.get("player")    # (row, col) or similar tuple
        self.inventory = list(obs.get("inventory", []))

        # Record the world feedback for this step (do not record our own action)
        feedback = obs.get("feedback", "").strip()
        if self.position is not None:
            line = f"at {self.position}: {feedback}"
        else:
            line = f"at unknown: {feedback}"
        self.history.append(line)

    def _format_memory(self):
        """Return a string with all memory entries (rule + evidence)."""
        parts = []
        for entry in self.memory.get("entries", []):
            rule = entry.get("rule", "").strip()
            evidence = entry.get("evidence_quote", "").strip()
            if rule and evidence:
                parts.append(f"- Rule: {rule}\n  Evidence: {evidence}")
            elif rule:
                parts.append(f"- Rule: {rule}")
        return "\n".join(parts) if parts else "(no memory entries)"

    def _build_prompt(self, obs):
        """Construct the prompt sent to the language model."""
        # Basic situational description
        pos_str = f"{self.position}" if self.position is not None else "unknown"
        inventory_str = ", ".join(self.inventory) if self.inventory else "nothing"

        # Recent short‑term record (last 10 lines)
        recent = "\n".join(self.history[-10:]) if self.history else "(no history yet)"

        # Memory entries (full rule + evidence)
        memory_str = self._format_memory()

        # Grid text (for reference)
        grid_str = obs.get("grid", "")

        prompt = f"""You are an agent navigating a grid world.

Current position: {pos_str}
Inventory: {inventory_str}
Steps taken so far: {self.steps}
Current grid:
{grid_str}

Memory entries (rule + evidence):
{memory_str}

Recent steps (position and world feedback):
{recent}

Think about where you are, what you hold, which memory entries are relevant now,
and decide on a single next action. End your reply with exactly one word on the
final line – one of: up, down, left, right, wait.

Action:"""
        return prompt

    def _extract_action(self, response):
        """Take the last non‑empty line of the response as the action."""
        lines = [ln.strip() for ln in response.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        # Accept only the five allowed actions; fallback to wait
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # Try to find a valid action somewhere in the line
        for word in ["up", "down", "left", "right", "wait"]:
            if re.search(rf"\b{word}\b", candidate):
                return word
        return "wait"

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def act(self, obs):
        """
        Decide the next action given the current observation.
        Returns one of: up, down, left, right, wait
        """
        # Update internal state based on the observation we just received
        self._update_state(obs)

        # Build the prompt for the language model
        prompt = self._build_prompt(obs)

        # Call the model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1
        self.steps += 1

        # Extract the action word from the model's reply
        action = self._extract_action(response)
        return action


def create_agent(model_fn, memory):
    """Factory function required by the interface."""
    return Agent(model_fn, memory)