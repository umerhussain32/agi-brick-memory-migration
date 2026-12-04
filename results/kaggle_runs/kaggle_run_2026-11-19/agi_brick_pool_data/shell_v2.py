# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   dict containing a list under the key "entries"
        """
        self.model_fn = model_fn
        self.memory = memory
        self.history = []          # short‑term episode record
        self.model_calls = 0

    def _locate_player(self, obs):
        """
        Return (row, col) of the '@' character.
        If _parse_grid provides a player coordinate, use it; otherwise fall back
        to scanning the grid text.
        """
        try:
            parsed = _parse_grid(obs)
            # Expecting a dict with a 'player' key like (r, c) or {'row':..., 'col':...}
            if isinstance(parsed, dict):
                if 'player' in parsed:
                    p = parsed['player']
                    if isinstance(p, (list, tuple)) and len(p) == 2:
                        return tuple(p)
                    if isinstance(p, dict) and 'row' in p and 'col' in p:
                        return (p['row'], p['col'])
        except Exception:
            pass

        # Fallback: scan the grid string
        grid = obs.get("grid", "")
        for r, line in enumerate(grid.splitlines()):
            c = line.find("@")
            if c != -1:
                return (r, c)
        # Unknown position
        return (None, None)

    def _format_memory(self):
        """
        Return a string with all memory entries shown in full.
        """
        lines = []
        for entry in self.memory.get("entries", []):
            src = entry.get("source_id", "unknown")
            rule = entry.get("rule", "")
            evidence = entry.get("evidence_quote", "")
            lines.append(f"{src}: {rule} Evidence: {evidence}")
        return "\n".join(lines)

    def _build_prompt(self, obs):
        """
        Construct the prompt sent to the language model.
        """
        pos = self._locate_player(obs)
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        # recent short‑term record (show all, could be trimmed later)
        history_text = "\n".join(self.history[-20:])  # keep last 20 lines for brevity

        memory_text = self._format_memory()

        prompt = (
            f"You are an agent navigating a grid world.\n"
            f"Current position: {pos}\n"
            f"Inventory: {inventory}\n"
            f"Steps taken so far: {steps}\n"
            f"\n"
            f"Recent episode history (position -> world feedback):\n"
            f"{history_text}\n"
            f"\n"
            f"Memory entries you have learned (showing rule and evidence):\n"
            f"{memory_text}\n"
            f"\n"
            f"Think about where you are, what you hold, which memory entries are relevant, "
            f"and decide on a single move.\n"
            f"On the final line output ONLY one action word from the set "
            f"[up, down, left, right, wait]."
        )
        return prompt

    def _extract_action(self, reply):
        """
        Take the model's reply and return the last non‑empty line's first word
        as the chosen action.
        """
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        last = lines[-1].lower()
        # keep only the first word
        action = last.split()[0]
        if action not in {"up", "down", "left", "right", "wait"}:
            # fallback: search for a valid action anywhere in the line
            for word in last.split():
                if word in {"up", "down", "left", "right", "wait"}:
                    return word
            return "wait"
        return action

    def act(self, obs):
        """
        Decide on an action based on the current observation.
        """
        # Record this step's feedback (world answer) together with our position
        pos = self._locate_player(obs)
        feedback = obs.get("feedback", "")
        self.history.append(f"at {pos} -> {feedback}")

        # Build prompt and query the model
        prompt = self._build_prompt(obs)
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the action word
        action = self._extract_action(reply)
        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)