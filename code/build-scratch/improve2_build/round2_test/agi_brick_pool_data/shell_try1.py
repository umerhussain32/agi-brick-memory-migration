# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that decides an action by prompting a language model.
    It keeps a short‑term record of the episode and can use the
    provided memory (a dict with a list under the key "entries").
    """

    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   dict containing a key "entries" (list of memory entries)
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # short‑term episode record: each element is a line like
        # "at (x, y) -> You moved."  (world feedback only)
        self.record = []          # type: list[str]

        # keep last known player position to include in the record
        self.last_pos = None

    # ------------------------------------------------------------------ #
    # Helper methods
    # ------------------------------------------------------------------ #
    def _update_record(self, obs):
        """Append a line describing the current position and the world's feedback."""
        # parse grid to obtain player position
        parsed = _parse_grid(obs)          # expected to return a dict with 'player' key
        pos = parsed.get("player") if isinstance(parsed, dict) else None
        if pos is None:
            # fallback: try to locate '@' in the raw grid text
            grid_text = obs.get("grid", "")
            for y, line in enumerate(grid_text.splitlines()):
                x = line.find("@")
                if x != -1:
                    pos = (x, y)
                    break

        # store for later use
        self.last_pos = pos

        feedback = obs.get("feedback", "").strip()
        if pos is not None:
            line = f"at {pos} -> {feedback}"
        else:
            line = f"at unknown -> {feedback}"
        self.record.append(line)

    def _format_memory(self):
        """Return a string with all memory entries shown in full."""
        lines = []
        for entry in self.memory.get("entries", []):
            # show the whole entry as a JSON line (compact)
            lines.append(json.dumps(entry, ensure_ascii=False))
        return "\n".join(lines)

    def _build_prompt(self, obs):
        """Construct the prompt sent to the language model."""
        # Ensure the short‑term record is up‑to‑date (feedback from this step)
        self._update_record(obs)

        # Current parsed information
        parsed = _parse_grid(obs)
        pos = self.last_pos or parsed.get("player") if isinstance(parsed, dict) else None
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        # Build sections
        header = "You are an agent navigating a grid world.\n"
        status = (
            f"Current position: {pos}\n"
            f"Inventory: {inventory}\n"
            f"Steps taken this episode: {steps}\n"
        )
        recent = "Recent short‑term record (most recent last):\n"
        recent += "\n".join(self.record[-10:]) + "\n"   # show last 10 lines

        memory_section = "Relevant memory entries (full statements with evidence):\n"
        memory_section += self._format_memory() + "\n"

        instruction = (
            "Think about where you are, what you hold, which memory rules apply now, "
            "and decide on a single move.\n"
            "Answer with a short reasoning paragraph (optional) and end the reply with "
            "exactly one action word on the final line: up, down, left, right, or wait.\n"
        )

        prompt = "\n".join([header, status, recent, memory_section, instruction])
        return prompt

    def _extract_action(self, response):
        """Extract the final action word from the model's response."""
        # split into lines, ignore empty trailing lines
        lines = [ln.strip() for ln in response.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        last_line = lines[-1].lower()
        # keep only the first word if there are extra tokens
        word = last_line.split()[0]
        if word in {"up", "down", "left", "right", "wait"}:
            return word
        # fallback: search anywhere in the last line
        m = re.search(r"\b(up|down|left|right|wait)\b", last_line)
        return m.group(1) if m else "wait"

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def act(self, obs):
        """
        Decide on an action given the current observation.
        Calls the model function and returns one of:
        up, down, left, right, wait
        """
        prompt = self._build_prompt(obs)

        # call the language model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        action = self._extract_action(response)
        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)