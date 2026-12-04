# shell_v2.py
import re
import json
import collections
from agents import _parse_grid  # used to turn the whole obs into a richer structure


class Agent:
    """
    An agent that decides actions by prompting a language model.
    It keeps a short‑term record of the episode, a map of visited cells
    and known walls, and can reference a provided long‑term memory.
    """

    def __init__(self, model_fn, memory):
        """
        Store the model function and the long‑term memory.
        Initialise episode history, a call counter and internal maps.
        """
        self.model_fn = model_fn
        self.memory = memory                      # dict with an "entries" list
        self.history = []                         # short‑term record strings
        self.model_calls = 0

        # internal state for the current episode
        self.visited = set()                      # {(r,c), ...}
        self.walls = set()                        # {(r,c), ...} cells known to be impassable
        self.last_action = None                   # action string used in previous step

    # ------------------------------------------------------------------ #
    # Helper utilities
    # ------------------------------------------------------------------ #
    @staticmethod
    def _find_player(grid_text):
        """Locate the '@' character in the grid text (1‑based coordinates)."""
        for i, line in enumerate(grid_text.splitlines()):
            col = line.find('@')
            if col != -1:
                return i + 1, col + 1
        return None, None

    @staticmethod
    def _format_memory_entries(entries):
        """Render each memory entry in full (as JSON) and join them."""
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
    def _target(pos, action):
        """Return the coordinate that would be reached by taking *action* from *pos*."""
        r, c = pos
        if action == "up":
            return r - 1, c
        if action == "down":
            return r + 1, c
        if action == "left":
            return r, c - 1
        if action == "right":
            return r, c + 1
        return r, c

    # ------------------------------------------------------------------ #
    # Core method
    # ------------------------------------------------------------------ #
    def act(self, obs):
        """
        Decide the next action given the current observation.
        The observation dict contains:
            - "grid": multiline string with '@' marking the player.
            - "inventory": list of item strings.
            - "steps": integer step count.
            - "feedback": the world's textual answer to the previous action.
        """
        # ------------------------------------------------------------------
        # 1. Update internal maps from the observation
        # ------------------------------------------------------------------
        r, c = self._find_player(obs.get("grid", ""))
        cur_pos = (r, c)

        # record the feedback together with the position we were at *before* the move
        feedback = obs.get("feedback", "")
        self.history.append(f"at ({r}, {c}) -> {feedback}")

        # remember we have been here
        if r is not None and c is not None:
            self.visited.add(cur_pos)

        # if the last feedback said a wall blocked us, mark the target cell as a wall
        if self.last_action and "A wall blocks you" in feedback:
            blocked = self._target(cur_pos, self.last_action)
            self.walls.add(blocked)

        # ------------------------------------------------------------------
        # 2. Build a prompt for the language model
        # ------------------------------------------------------------------
        recent = "\n".join(self.history[-20:])          # tail of short‑term record
        memory_str = self._format_memory_entries(self.memory.get("entries", []))

        # compute possible moves (ignore known walls, stay inside the grid if we can)
        possible = []
        for a in ("up", "down", "left", "right"):
            tgt = self._target(cur_pos, a)
            if tgt not in self.walls:
                possible.append(a)

        # prefer moves that lead to unvisited cells
        unvisited = [a for a in possible if self._target(cur_pos, a) not in self.visited]

        prompt = (
            "You are an autonomous agent navigating a grid‑world.\n"
            f"Current position: ({r}, {c})\n"
            f"Inventory: {obs.get('inventory', [])}\n"
            f"Steps taken so far: {obs.get('steps', 0)}\n"
            "\n"
            "Recent episode record (most recent last):\n"
            f"{recent}\n"
            "\n"
            "Long‑term memory entries (full statements with evidence):\n"
            f"{memory_str}\n"
            "\n"
            "Known walls (cannot be entered): " + ", ".join(str(w) for w in sorted(self.walls)) + "\n"
            "Visited cells: " + ", ".join(str(v) for v in sorted(self.visited)) + "\n"
            "\n"
            "Possible actions now: " + ", ".join(possible) + "\n"
            "Actions that would explore new ground: " + (", ".join(unvisited) or "none") + "\n"
            "\n"
            "Think about where you are, what you hold, which memory entries are relevant, "
            "and pick a sensible next move. End your reply with a single action word "
            "(up, down, left, right, or wait) on its own line.\n"
        )

        # ------------------------------------------------------------------
        # 3. Query the language model
        # ------------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 4. Extract the action and sanity‑check it
        # ------------------------------------------------------------------
        action = self._extract_action(reply)

        # if the model suggests an impossible move, fall back to a safe choice
        if action not in possible:
            if unvisited:
                action = unvisited[0]
            elif possible:
                action = possible[0]
            else:
                action = "wait"

        # remember for the next step's wall inference
        self.last_action = action

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)