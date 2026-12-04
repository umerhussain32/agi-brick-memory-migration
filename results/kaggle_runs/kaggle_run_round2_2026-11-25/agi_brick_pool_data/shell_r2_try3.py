# shell_v2.py
import re
import json
import collections
from agents import _parse_grid  # imported for grid parsing


class Agent:
    """
    Agent that decides actions by prompting a language model.
    It keeps a short‑term episode record, a set of visited cells,
    and can reference a provided long‑term memory.
    """

    def __init__(self, model_fn, memory):
        """
        Store the model function and the long‑term memory.
        Initialise episode history, visited cells and a call counter.
        """
        self.model_fn = model_fn
        self.memory = memory                      # dict with an "entries" list
        self.history = []                         # short‑term record strings
        self.visited = set()                      # {(row, col), ...}
        self.model_calls = 0

    # ------------------------------------------------------------------ #
    # Helper utilities
    # ------------------------------------------------------------------ #
    @staticmethod
    def _format_memory_entries(entries):
        """Render each memory entry in full (as JSON) and join them."""
        return "\n".join(json.dumps(e, ensure_ascii=False) for e in entries)

    @staticmethod
    def _extract_action(reply: str) -> str:
        """
        Return the last non‑empty line that looks like a valid action.
        If none is found, fall back to ``wait``.
        """
        for line in reversed(reply.splitlines()):
            line = line.strip().lower()
            if not line:
                continue
            if line in {"up", "down", "left", "right", "wait"}:
                return line
            m = re.search(r"\b(up|down|left|right|wait)\b", line)
            if m:
                return m.group(1)
        return "wait"

    @staticmethod
    def _adjacent(pos, direction):
        """Return the coordinate resulting from moving one step in *direction*."""
        r, c = pos
        if direction == "up":
            return r - 1, c
        if direction == "down":
            return r + 1, c
        if direction == "left":
            return r, c - 1
        if direction == "right":
            return r, c + 1
        return r, c

    # ------------------------------------------------------------------ #
    # Core method
    # ------------------------------------------------------------------ #
    def act(self, obs):
        """
        Decide the next action given the current observation.

        ``obs`` contains:
            - "grid": multiline string with '@' marking the player.
            - "inventory": list of item strings.
            - "steps": integer step count.
            - "feedback": the world's textual answer to the previous action.
        """
        # ------------------------------------------------------------------
        # 1. Parse the grid (player position, walls, items)
        # ------------------------------------------------------------------
        parsed = _parse_grid(obs)                     # expected to return a dict
        player = parsed.get("player")                 # (row, col) 1‑based
        walls = parsed.get("walls", set())            # set of (row, col)
        items = parsed.get("items", {})                # {(row, col): "description", ...}

        # safety fallback if parsing failed
        if not player:
            # try a very naive fallback – search '@' manually
            grid_text = obs.get("grid", "")
            for i, line in enumerate(grid_text.splitlines()):
                j = line.find("@")
                if j != -1:
                    player = (i + 1, j + 1)
                    break
        r, c = player if player else (None, None)

        # ------------------------------------------------------------------
        # 2. Update short‑term record
        # ------------------------------------------------------------------
        feedback = obs.get("feedback", "")
        self.history.append(f"at ({r}, {c}) -> {feedback}")
        if r is not None:
            self.visited.add((r, c))

        # ------------------------------------------------------------------
        # 3. Determine feasible actions
        # ------------------------------------------------------------------
        possible = []
        for d in ("up", "down", "left", "right"):
            nr, nc = self._adjacent((r, c), d)
            if (nr, nc) not in walls:
                possible.append(d)

        # if nothing is reachable (should not happen) fall back to wait
        if not possible:
            possible = ["wait"]

        # ------------------------------------------------------------------
        # 4. Build the prompt
        # ------------------------------------------------------------------
        short_term = "\n".join(self.history[-20:])          # recent tail
        memory_str = self._format_memory_entries(
            self.memory.get("entries", [])
        )

        # highlight items that are on adjacent cells
        adj_items = []
        for d in possible:
            nr, nc = self._adjacent((r, c), d)
            if (nr, nc) in items:
                adj_items.append(f"{d}: {items[(nr, nc)]}")

        adj_items_block = (
            "\n".join(adj_items) if adj_items else "none"
        )

        prompt = (
            "You are an autonomous agent navigating a grid‑world.\n"
            f"Current position: ({r}, {c})\n"
            f"Inventory: {obs.get('inventory', [])}\n"
            f"Steps taken: {obs.get('steps', 0)}\n"
            "\n"
            "Recent episode record (most recent last):\n"
            f"{short_term}\n"
            "\n"
            "Long‑term memory entries (full statements with evidence):\n"
            f"{memory_str}\n"
            "\n"
            "Visible adjacent items (direction: description):\n"
            f"{adj_items_block}\n"
            "\n"
            "Possible actions (avoid walls): " + ", ".join(possible) + "\n"
            "\n"
            "Consider where you are, what you hold, which memory entries are relevant, "
            "and which adjacent tile looks most promising. "
            "End your reply with a single action word (up, down, left, right, or wait) "
            "on its own line.\n"
        )

        # ------------------------------------------------------------------
        # 5. Query the language model
        # ------------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 6. Extract the action
        # ------------------------------------------------------------------
        action = self._extract_action(reply)

        # ------------------------------------------------------------------
        # 7. Guard against illegal moves (just in case the model hallucinates)
        # ------------------------------------------------------------------
        if action not in possible:
            # pick the first legal move; if none, wait
            action = possible[0] if possible else "wait"

        return action


def create_agent(model_fn, memory):
    """Factory function required by the evaluation harness."""
    return Agent(model_fn, memory)