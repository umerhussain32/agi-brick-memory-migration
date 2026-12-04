# shell_v2.py
import re
import json
import collections
from agents import _parse_grid  # imported for possible external use


class Agent:
    """
    An agent that decides actions by prompting a language model.
    It keeps a short‑term record of the episode, tracks directions that
    have been reported as blocked, and can reference a provided long‑term
    memory (list of notes/facts).
    """

    def __init__(self, model_fn, memory):
        """
        Store the model function and the long‑term memory.
        Initialise episode history, a call counter and a blocked‑direction set.
        """
        self.model_fn = model_fn
        self.memory = memory                      # expected dict with an "entries" list
        self.history = []                         # short‑term record strings
        self.model_calls = 0
        self.blocked = set()                      # directions that were just reported as blocked
        self.last_action = None                   # action taken in the previous step

    # ------------------------------------------------------------------ #
    # Helper utilities
    # ------------------------------------------------------------------ #
    @staticmethod
    def _find_player(grid_text):
        """
        Locate the '@' character in the grid text.
        Returns (row, col) using 1‑based indexing.
        If not found, returns (None, None).
        """
        for i, line in enumerate(grid_text.splitlines()):
            col = line.find('@')
            if col != -1:
                return i + 1, col + 1
        return None, None

    @staticmethod
    def _format_memory_entries(entries):
        """
        Render each memory entry in full (as JSON) and join them.
        """
        formatted = []
        for e in entries:
            formatted.append(json.dumps(e, ensure_ascii=False))
        return "\n".join(formatted)

    @staticmethod
    def _extract_action(reply):
        """
        Return the last non‑empty line of the reply, stripped.
        If it is not a recognised action, fall back to 'wait'.
        """
        for line in reversed(reply.splitlines()):
            line = line.strip().lower()
            if line:
                if line in {"up", "down", "left", "right", "wait"}:
                    return line
                # sometimes the model may embed the word in punctuation
                m = re.search(r"\b(up|down|left|right|wait)\b", line)
                if m:
                    return m.group(1)
                break
        return "wait"

    @staticmethod
    def _fallback_action(blocked):
        """
        Very simple fallback policy when the model suggests a blocked direction.
        Tries the directions in a fixed priority order, skipping those known to be blocked.
        """
        for cand in ("up", "right", "down", "left", "wait"):
            if cand not in blocked:
                return cand
        return "wait"

    # ------------------------------------------------------------------ #
    # Core method
    # ------------------------------------------------------------------ #
    def act(self, obs):
        """
        Decide the next action given the current observation.
        The observation dict contains:
            - "grid": a multiline string with '@' marking the player.
            - "inventory": list of item strings.
            - "steps": integer step count.
            - "feedback": the world's textual answer to the previous action.
        """
        # ------------------------------------------------------------------
        # 1. Update short‑term record
        # ------------------------------------------------------------------
        r, c = self._find_player(obs.get("grid", ""))
        feedback = obs.get("feedback", "")

        # Record format required by the specification:
        #   "at (row, col) -> feedback"
        self.history.append(f"at ({r}, {c}) -> {feedback}")

        # ------------------------------------------------------------------
        # 2. Update blocked‑direction set from the *previous* feedback
        # ------------------------------------------------------------------
        if self.last_action and feedback:
            low = feedback.lower()
            if "wall blocks you" in low:
                self.blocked.add(self.last_action)
            else:
                # if the last action succeeded, we can clear it from blocked
                self.blocked.discard(self.last_action)

        # ------------------------------------------------------------------
        # 3. Build the prompt for the language model
        # ------------------------------------------------------------------
        short_term = "\n".join(self.history[-20:])          # recent tail for brevity
        memory_str = self._format_memory_entries(self.memory.get("entries", []))

        prompt = (
            "You are an autonomous agent navigating a grid‑world.\n"
            f"Current position: ({r}, {c})\n"
            f"Inventory: {obs.get('inventory', [])}\n"
            f"Steps taken so far: {obs.get('steps', 0)}\n"
            "\n"
            "Recent episode record (most recent last):\n"
            f"{short_term}\n"
            "\n"
            "Long‑term memory entries (full statements with evidence):\n"
            f"{memory_str}\n"
            "\n"
            "Consider where you are, what you hold, which memory entries are relevant now, "
            "and devise a short plan for the next move. End your reply with a single action "
            "word (up, down, left, right, or wait) on its own line.\n"
        )

        # ------------------------------------------------------------------
        # 4. Query the language model
        # ------------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 5. Extract the action and guard against known blocked directions
        # ------------------------------------------------------------------
        action = self._extract_action(reply)

        if action in self.blocked:
            # The model suggested a direction we already know is blocked;
            # replace it with a simple fallback choice.
            action = self._fallback_action(self.blocked)

        # Remember the action for the next step's blocked‑direction update
        self.last_action = action

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)