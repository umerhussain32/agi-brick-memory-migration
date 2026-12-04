# shell_v2.py
import re
import json
import collections
from agents import _parse_grid

# ----------------------------------------------------------------------
# Agent definition
# ----------------------------------------------------------------------
class Agent:
    """
    An agent that decides actions by prompting a language model.
    It keeps a short‑term episode record, shows relevant memory entries,
    and extracts a single action word from the model's reply.
    """

    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt, max_new_tokens, temperature) -> str
        memory   : dict with a key "entries" containing the migrated memory
        """
        self.model_fn = model_fn
        self.memory = memory or {}
        self.model_calls = 0                     # how many times we called the model
        self.history = []                        # short‑term episode record
        self.position = None                     # (row, col) of the agent

    # ------------------------------------------------------------------
    # Helper: parse the observation to obtain the agent's position
    # ------------------------------------------------------------------
    def _update_position(self, obs):
        """Extract the current '@' location using _parse_grid."""
        parsed = _parse_grid(obs)

        # Some versions of _parse_grid return a tuple; guard against it
        if isinstance(parsed, tuple):
            parsed = parsed[0] if parsed else {}

        # Expected keys are "you" or "player"
        pos = parsed.get("you") or parsed.get("player")
        if pos:
            self.position = pos

    # ------------------------------------------------------------------
    # Helper: format memory entries for the prompt
    # ------------------------------------------------------------------
    def _format_memory(self):
        lines = []
        for entry in self.memory.get("entries", []):
            # Show the whole entry: rule + evidence (or any text field)
            parts = []
            if "rule" in entry:
                parts.append(entry["rule"])
            if "evidence_quote" in entry:
                parts.append(entry["evidence_quote"])
            if "text" in entry:
                parts.append(entry["text"])
            if parts:
                lines.append("- " + " ".join(parts))
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Core method required by the interface
    # ------------------------------------------------------------------
    def act(self, obs):
        """
        Decide the next action given the current observation.
        Returns one of: up, down, left, right, wait
        """
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 1. Update position from the observation
        # ------------------------------------------------------------------
        self._update_position(obs)

        # ------------------------------------------------------------------
        # 2. Record this step (position + world feedback)
        # ------------------------------------------------------------------
        feedback = obs.get("feedback", "")
        pos_repr = self.position if self.position is not None else "unknown"
        self.history.append(f"at {pos_repr} -> {feedback}")

        # ------------------------------------------------------------------
        # 3. Build the prompt for the language model
        # ------------------------------------------------------------------
        # recent short‑term record (show the whole episode so far)
        recent_history = "\n".join(self.history)

        # inventory string
        inventory = ", ".join(obs.get("inventory", []))

        # memory entries
        memory_str = self._format_memory()
        if not memory_str:
            memory_str = "(no memory entries available)"

        prompt = f"""You are a robot navigating a grid world.
Current position: {self.position}
Inventory: [{inventory}]

Recent steps (position → world feedback):
{recent_history}

Memory entries you have learned (rule + evidence):
{memory_str}

Think about where you are, what you hold, which memories apply now, and devise a short plan.
End your reply with exactly one action word (up, down, left, right, wait) on its own line."""
        # ------------------------------------------------------------------
        # 4. Query the model
        # ------------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # ------------------------------------------------------------------
        # 5. Extract the final action word
        # ------------------------------------------------------------------
        action = None
        for line in reversed(reply.strip().splitlines()):
            word = line.strip().lower()
            if word in {"up", "down", "left", "right", "wait"}:
                action = word
                break

        # Fallback – should never happen, but keep the agent alive
        if action is None:
            action = "wait"

        return action


# ----------------------------------------------------------------------
# Factory function required by the specification
# ----------------------------------------------------------------------
def create_agent(model_fn, memory):
    """Return a new Agent instance."""
    return Agent(model_fn, memory)