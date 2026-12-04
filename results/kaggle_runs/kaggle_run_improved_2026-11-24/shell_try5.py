# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    def __init__(self, model_fn, memory):
        """
        model_fn:  (prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:    dict with a key "entries" containing note/fact dictionaries
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # episode‑long short‑term record (list of strings)
        self.history = []          # e.g. "at (2,3) did right -> You picked up a key."
        self.last_action = None    # action word we issued on previous step
        self.position = None       # (row, col) of the agent after last move

    def _format_memory(self):
        """Return a string with all memory entries (rule + evidence)."""
        parts = []
        for entry in self.memory.get("entries", []):
            # Only include notes that have a rule and evidence_quote
            rule = entry.get("rule")
            evidence = entry.get("evidence_quote")
            if rule and evidence:
                parts.append(f"- Rule: {rule}\n  Evidence: {evidence}")
        return "\n".join(parts) if parts else "No memory entries."

    def _build_prompt(self, obs):
        """Construct the prompt sent to the language model."""
        # Update position from the current observation
        parsed = _parse_grid(obs)          # expected to contain a 'player' key
        self.position = parsed.get("player", (0, 0))

        # Record the previous step (if any)
        if self.last_action is not None:
            feedback = obs.get("feedback", "")
            line = f"at {self.position} did {self.last_action} -> {feedback}"
            self.history.append(line)

        # Short‑term record (most recent 10 lines to keep prompt short)
        recent_history = "\n".join(self.history[-10:]) or "No prior actions."

        # Inventory and step count
        inventory = ", ".join(obs.get("inventory", [])) or "empty"
        steps = obs.get("steps", 0)

        # Memory dump
        memory_text = self._format_memory()

        # Prompt layout
        prompt = f"""You are playing a grid‑world game.

Current position: {self.position}
Inventory: {inventory}
Step count: {steps}
Last feedback: {obs.get("feedback","")}

Recent history (most recent first):
{recent_history}

Relevant notes from memory:
{memory_text}

Think about where you are, what you hold, which notes may apply now,
and decide on a single next move. Respond with a brief plan
followed by the action word on the final line alone (one of: up, down, left, right, wait)."""

        return prompt

    def act(self, obs):
        """
        Given the current observation, decide on an action.
        Returns one of: up, down, left, right, wait
        """
        prompt = self._build_prompt(obs)

        # Call the model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the last non‑empty line
        lines = [ln.strip() for ln in response.strip().splitlines() if ln.strip()]
        if not lines:
            chosen = "wait"
        else:
            chosen = lines[-1].lower()

        # Validate action
        if chosen not in {"up", "down", "left", "right", "wait"}:
            # fallback: look for a valid word anywhere in the response
            match = re.search(r"\b(up|down|left|right|wait)\b", chosen)
            chosen = match.group(1) if match else "wait"

        self.last_action = chosen
        return chosen


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)