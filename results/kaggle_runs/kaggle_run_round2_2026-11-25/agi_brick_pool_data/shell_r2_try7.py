# shell_v2.py
import re
import json
import collections
from agents import _parse_grid  # noqa: F401  (imported for possible external use)


class Agent:
    """
    An agent that decides actions by prompting a language model.
    It keeps a short‑term record of the episode, tracks visited cells,
    and can reference a provided long‑term memory.
    """

    def __init__(self, model_fn, memory):
        """
        Store the model function and the long‑term memory.
        Initialise episode history, a visited‑cell set and a call counter.
        """
        self.model_fn = model_fn
        self.memory = memory                      # expected to be a dict with an "entries" list
        self.history = []                         # list of short‑term record strings
        self.visited = set()                      # set of (row, col) tuples we have stood on
        self.model_calls = 0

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
                return i + 1, col + 1          # 1‑based coordinates
        return None, None

    @staticmethod
    def _format_memory_entries(entries):
        """
        Render each memory entry in full (as JSON) and join them.
        """
        formatted = [json.dumps(e, ensure_ascii=False) for e in entries]
        return "\n".join(formatted)

    @staticmethod
    def _extract_action(reply):
        """
        Return the last non‑empty line of the reply, stripped.
        If it is not a recognised action, fall back to 'wait'.
        """
        for line in reversed(reply.splitlines()):
            line = line.strip().lower()
            if not line:
                continue
            if line in {"up", "down", "left", "right", "wait"}:
                return line
            # fallback: look for a word inside the line
            m = re.search(r"\b(up|down|left|right|wait)\b", line)
            if m:
                return m.group(1)
            break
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
        # --------------------------------------------------------------
        # 1. Update short‑term record and visited set
        # --------------------------------------------------------------
        r, c = self._find_player(obs.get("grid", ""))
        feedback = obs.get("feedback", "")
        # Record format required by the spec: position + world answer
        self.history.append(f"at ({r}, {c}) -> {feedback}")

        if r is not None and c is not None:
            self.visited.add((r, c))

        # --------------------------------------------------------------
        # 2. Build the prompt
        # --------------------------------------------------------------
        # recent tail (up to 20 lines) – keeps prompt short
        recent = "\n".join(self.history[-20:])

        # full memory entries (as JSON strings)
        memory_str = self._format_memory_entries(self.memory.get("entries", []))

        # derived statistics – all numbers come from our own record
        steps_taken = obs.get("steps", 0)
        unique_cells = len(self.visited)

        prompt = (
            "You are an autonomous agent navigating a grid‑world.\n"
            f"Current position: ({r}, {c})\n"
            f"Inventory: {obs.get('inventory', [])}\n"
            f"Steps taken so far: {steps_taken}\n"
            f"Unique cells visited: {unique_cells}\n"
            "\n"
            "Recent episode record (most recent last):\n"
            f"{recent}\n"
            "\n"
            "Long‑term memory entries (full statements with evidence):\n"
            f"{memory_str}\n"
            "\n"
            "Consider where you are, what you hold, which memory entries are relevant now, "
            "and devise a short plan for the next move. End your reply with a single action "
            "word (up, down, left, right, or wait) on its own line.\n"
        )

        # --------------------------------------------------------------
        # 3. Query the language model
        # --------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # --------------------------------------------------------------
        # 4. Extract the action
        # --------------------------------------------------------------
        action = self._extract_action(reply)

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)