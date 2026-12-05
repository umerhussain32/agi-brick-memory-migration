# shell_v2.py
import re
import json
import collections
from agents import _parse_grid

# ----------------------------------------------------------------------
# Helper to safely extract the parsed dict from _parse_grid which may
# return a dict or a tuple containing a dict.
# ----------------------------------------------------------------------
def _extract_parsed(obs):
    result = _parse_grid(obs)
    if isinstance(result, dict):
        return result
    if isinstance(result, tuple):
        for part in result:
            if isinstance(part, dict):
                return part
    # Fallback – empty dict
    return {}

# ----------------------------------------------------------------------
# Agent definition
# ----------------------------------------------------------------------
class Agent:
    def __init__(self, model_fn, memory):
        # store the model function and the given memory (a dict with "entries")
        self.model_fn = model_fn
        self.memory = memory

        # internal bookkeeping
        self.model_calls = 0                     # how many times we called the model
        self.position = None                     # (x, y) tuple of current player location
        self.history = []                        # short‑term record lines
        self.last_action = None                  # action word we issued on previous turn
        self.last_position = None                # position we were at when we issued that action

    # ------------------------------------------------------------------
    # Build the prompt that will be sent to the language model.
    # ------------------------------------------------------------------
    def _build_prompt(self, obs):
        lines = []

        # 1. short‑term record
        if self.history:
            lines.append("Short‑term record:")
            lines.extend(self.history)

        # 2. memory entries – show rule and its evidence in full
        entries = self.memory.get("entries", [])
        if entries:
            lines.append("\nRelevant memory entries:")
            for e in entries:
                rule = e.get("rule", "").strip()
                evidence = e.get("evidence_quote", "").strip()
                lines.append(f"- Rule: {rule} Evidence: {evidence}")

        # 3. current observation details
        lines.append("\nCurrent observation:")
        lines.append(f"Position: {self.position}")
        lines.append(f"Inventory: {obs.get('inventory', [])}")
        lines.append(f"Steps taken: {obs.get('steps', 0)}")
        lines.append(f"Last feedback: {obs.get('feedback', '')}")

        # 4. planning request
        lines.append("\nThink about where you are, what you hold, which memory entries matter now, and decide on a single move.")
        lines.append("Answer with exactly one action word (up, down, left, right, wait) on the final line.")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Extract the final action word from the model's reply.
    # ------------------------------------------------------------------
    def _extract_action(self, reply):
        # Find all occurrences of the allowed words; take the last one.
        matches = re.findall(r"\b(up|down|left|right|wait)\b", reply, flags=re.IGNORECASE)
        if matches:
            return matches[-1].lower()
        # Fallback – default to wait if nothing found
        return "wait"

    # ------------------------------------------------------------------
    # Main act method – called each turn with the latest observation.
    # ------------------------------------------------------------------
    def act(self, obs):
        # ------------------------------------------------------------------
        # 1. Record the previous turn (if any)
        # ------------------------------------------------------------------
        if self.last_action is not None and self.last_position is not None:
            feedback = obs.get("feedback", "")
            record_line = f"at {self.last_position} did {self.last_action} -> {feedback}"
            self.history.append(record_line)

        # ------------------------------------------------------------------
        # 2. Update current position from the observation
        # ------------------------------------------------------------------
        parsed = _extract_parsed(obs)
        # parsed may contain a "player" key with (x, y)
        self.position = parsed.get("player", self.position)

        # ------------------------------------------------------------------
        # 3. Build prompt and query the model
        # ------------------------------------------------------------------
        prompt = self._build_prompt(obs)
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 4. Determine the action
        # ------------------------------------------------------------------
        action = self._extract_action(reply)

        # ------------------------------------------------------------------
        # 5. Store state for the next turn's record
        # ------------------------------------------------------------------
        self.last_action = action
        self.last_position = self.position  # position before the move we are about to make

        # ------------------------------------------------------------------
        # 6. Return the chosen action word
        # ------------------------------------------------------------------
        return action


# ----------------------------------------------------------------------
# Factory function required by the interface
# ----------------------------------------------------------------------
def create_agent(model_fn, memory):
    return Agent(model_fn, memory)