# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that decides an action (up/down/left/right/wait) by prompting a language model.
    It keeps a short‑term episode log and counts model calls.
    """

    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   dict with a key "entries" containing a list of memory entries
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # short‑term episode record: list of strings "at (r, c) -> feedback"
        self.episode_log = []

        # current state
        self.position = None          # (row, col)
        self.inventory = []           # list of strings
        self.steps = 0

    # --------------------------------------------------------------------- #
    # Helper methods
    # --------------------------------------------------------------------- #
    def _update_state(self, obs):
        """Extract current position, inventory and steps from the observation."""
        # _parse_grid expects the whole obs dict and returns a dict that
        # contains at least a "player" entry (row, col).  Guard against missing data.
        parsed = _parse_grid(obs) if callable(_parse_grid) else {}
        self.position = parsed.get("player") if isinstance(parsed, dict) else None

        # inventory is given directly in obs
        self.inventory = list(obs.get("inventory", []))

        # steps counter from obs (may be missing in some environments)
        self.steps = int(obs.get("steps", 0))

    def _format_memory(self):
        """Return a string that contains every memory entry in full (rule + evidence)."""
        entries = self.memory.get("entries", [])
        lines = []
        for e in entries:
            # each entry may have different fields; we keep everything that looks useful
            rule = e.get("rule")
            evidence = e.get("evidence_quote") or e.get("text")
            if rule and evidence:
                lines.append(f"- Rule: {rule}\n  Evidence: {evidence}")
            elif rule:
                lines.append(f"- Rule: {rule}")
            elif evidence:
                lines.append(f"- Evidence: {evidence}")
        return "\n".join(lines)

    def _build_prompt(self, obs):
        """Compose the prompt sent to the language model."""
        # Update internal state first
        self._update_state(obs)

        # short‑term record (most recent 10 steps for brevity)
        recent_log = "\n".join(self.episode_log[-10:])

        # current status line
        pos_str = f"({self.position[0]}, {self.position[1]})" if self.position else "unknown"
        inv_str = ", ".join(self.inventory) if self.inventory else "nothing"
        status = f"Current position: {pos_str}\nInventory: {inv_str}\nSteps taken: {self.steps}"

        # memory dump
        memory_str = self._format_memory()

        # Prompt template
        prompt = (
            "You are an agent navigating a grid world.\n"
            "Your short‑term record of the last steps (position → world feedback):\n"
            f"{recent_log if recent_log else '(no prior steps)'}\n\n"
            "Relevant memory entries you have learned:\n"
            f"{memory_str if memory_str else '(no memory)'}\n\n"
            "Current situation:\n"
            f"{status}\n"
            "World feedback for this step: " + (obs.get("feedback", "(no feedback)") + "\n")
            "Think briefly about where you are, what you hold, which memory rules apply, "
            "and decide on a single move.\n"
            "Answer with exactly one action word on the last line (up, down, left, right, wait)."
        )
        return prompt

    def _extract_action(self, response):
        """Take the last non‑empty line of the model response as the action."""
        lines = [ln.strip() for ln in response.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        # Accept only the five allowed actions; fallback to wait
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # Try to find a valid action word somewhere in the line
        for word in ["up", "down", "left", "right", "wait"]:
            if re.search(rf"\b{word}\b", candidate):
                return word
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide an action based on the current observation.
        Returns one of: up, down, left, right, wait
        """
        # Record the feedback from the previous step (if we already have a position)
        feedback = obs.get("feedback", "")
        if self.position is not None:
            self.episode_log.append(f"at {self.position} -> {feedback}")

        # Build prompt and query the model
        prompt = self._build_prompt(obs)
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the action word
        action = self._extract_action(response)
        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)