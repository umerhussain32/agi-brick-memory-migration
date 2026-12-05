# shell_v2.py
import re
import json
import collections
from agents import _parse_grid  # noqa: F401  (imported for possible external use)


class Agent:
    """
    An agent that decides actions by prompting a language model.
    It keeps a short‑term episode record, a set of visited cells,
    and a counter of consecutive “wait” actions to steer the model
    away from getting stuck.
    """

    def __init__(self, model_fn, memory):
        """
        Store the model function and the long‑term memory.
        Initialise episode history, visited cells, wait counter and a call counter.
        """
        self.model_fn = model_fn
        self.memory = memory                      # dict with an "entries" list
        self.history = []                         # short‑term record strings
        self.visited = set()                      # {(row, col), ...}
        self.consec_wait = 0                      # how many waits in a row
        self.last_action = None                   # last action we returned
        self.model_calls = 0

    # ------------------------------------------------------------------ #
    # Helper utilities
    # ------------------------------------------------------------------ #
    @staticmethod
    def _find_player(grid_text):
        """
        Locate the '@' character in the grid text.
        Returns (row, col) using 1‑based indexing, or (None, None) if not found.
        """
        for i, line in enumerate(grid_text.splitlines()):
            col = line.find('@')
            if col != -1:
                return i + 1, col + 1
        return None, None

    @staticmethod
    def _format_memory_entries(entries):
        """
        Render each memory entry in full (as JSON) and join them with newlines.
        """
        return "\n".join(json.dumps(e, ensure_ascii=False) for e in entries)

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
            m = re.search(r"\b(up|down|left|right|wait)\b", line)
            if m:
                return m.group(1)
            break
        return "wait"

    @staticmethod
    def _adjacent_positions(r, c):
        """Return the four orthogonal neighbour coordinates (row, col)."""
        return {
            "up": (r - 1, c),
            "down": (r + 1, c),
            "left": (r, c - 1),
            "right": (r, c + 1),
        }

    def _possible_moves(self, grid_text, r, c):
        """
        Very light‑weight inference of walkable neighbours.
        Anything that is a space or one of the known symbols (., @, key, door, etc.)
        is considered passable; everything else is treated as a wall.
        Returns a dict {direction: (row, col)} for passable moves.
        """
        moves = {}
        rows = grid_text.splitlines()
        max_row = len(rows)
        max_col = max(len(row) for row in rows) if rows else 0

        for direction, (nr, nc) in self._adjacent_positions(r, c).items():
            if 1 <= nr <= max_row and 1 <= nc <= max_col:
                # grid is 1‑based; fetch character safely
                line = rows[nr - 1]
                ch = line[nc - 1] if nc - 1 < len(line) else " "
                if ch == " " or ch in ".@#":   # '.' floor, '@' player, '#' maybe door/key placeholder
                    moves[direction] = (nr, nc)
        return moves

    # ------------------------------------------------------------------ #
    # Core method
    # ------------------------------------------------------------------ #
    def act(self, obs):
        """
        Decide the next action given the current observation.
        Observation dict contains:
            - "grid": multiline string with '@' marking the player.
            - "inventory": list of item strings.
            - "steps": integer step count.
            - "feedback": the world's textual answer to the previous action.
        """
        # ------------------------------------------------------------------
        # 1. Update short‑term record and visited set
        # ------------------------------------------------------------------
        r, c = self._find_player(obs.get("grid", ""))
        feedback = obs.get("feedback", "")
        self.history.append(f"at ({r}, {c}) -> {feedback}")

        if r is not None and c is not None:
            self.visited.add((r, c))

        # ------------------------------------------------------------------
        # 2. Update wait‑streak counter
        # ------------------------------------------------------------------
        if self.last_action == "wait":
            self.consec_wait += 1
        else:
            self.consec_wait = 0

        # ------------------------------------------------------------------
        # 3. Build the prompt
        # ------------------------------------------------------------------
        recent = "\n".join(self.history[-20:])          # tail of episode record
        memory_str = self._format_memory_entries(
            self.memory.get("entries", [])
        )
        visited_cnt = len(self.visited)
        possible = self._possible_moves(obs.get("grid", ""), r, c)
        possible_dirs = ", ".join(sorted(possible.keys())) or "none"

        prompt = (
            "You are an autonomous agent navigating a grid‑world.\n"
            f"Current position: ({r}, {c})\n"
            f"Inventory: {obs.get('inventory', [])}\n"
            f"Steps taken: {obs.get('steps', 0)}\n"
            f"Unique cells visited so far: {visited_cnt}\n"
            f"Possible moves from here: {possible_dirs}\n"
            f"Consecutive waits so far: {self.consec_wait}\n"
            "\n"
            "Recent episode record (most recent last):\n"
            f"{recent}\n"
            "\n"
            "Long‑term memory entries (full statements with evidence):\n"
            f"{memory_str}\n"
            "\n"
            "Think about where you are, what you hold, which memory entries are relevant, "
            "and which direction will advance you toward the exit while avoiding loops. "
            "If you have been waiting for many steps, choose a movement direction instead. "
            "End your reply with a single action word (up, down, left, right, or wait) on its own line.\n"
        )

        # ------------------------------------------------------------------
        # 4. Query the language model
        # ------------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 5. Extract the action and store it
        # ------------------------------------------------------------------
        action = self._extract_action(reply)
        self.last_action = action

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)