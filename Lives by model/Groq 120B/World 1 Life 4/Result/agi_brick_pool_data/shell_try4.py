# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Agent that talks to a language model to decide the next move in a gridworld.
    It keeps a short‑term episode record, shows relevant memory entries,
    and asks the model to think before outputting a single action word.
    """

    ACTIONS = {"up", "down", "left", "right", "wait"}

    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   dict containing a key "entries" with the migrated memory.
        """
        self.model_fn = model_fn
        self.memory = memory
        self.history = []          # short‑term record: ["at (x, y) -> feedback", ...]
        self.model_calls = 0

    # --------------------------------------------------------------------- #
    # Helper: extract your position from the parsed grid representation.
    # --------------------------------------------------------------------- #
    def _extract_position(self, parsed):
        """
        _parse_grid may return a dict or a list.
        We look for the entry that represents the player (type "you" or "player")
        and return its position as a tuple (row, col).  If nothing is found,
        (None, None) is returned.
        """
        # dict case – some implementations expose a direct mapping
        if isinstance(parsed, dict):
            you = parsed.get("you") or parsed.get("player")
            if you:
                return self._coerce_position(you)

        # list case – each element is expected to be a dict with "type" and "pos"
        if isinstance(parsed, list):
            for entry in parsed:
                if not isinstance(entry, dict):
                    continue
                typ = entry.get("type") or entry.get("entity")
                if typ in ("you", "player"):
                    pos = entry.get("pos") or entry.get("position")
                    return self._coerce_position(pos)

        # fallback – unknown format
        return (None, None)

    def _coerce_position(self, pos):
        """
        Accepts several possible representations of a position and returns
        a (row, col) tuple of ints.  If conversion fails, returns (None, None).
        """
        if isinstance(pos, (list, tuple)) and len(pos) == 2:
            try:
                return int(pos[0]), int(pos[1])
            except Exception:
                pass
        if isinstance(pos, str):
            # common format: "(x, y)" or "x,y"
            m = re.search(r"(-?\d+)\s*,\s*(-?\d+)", pos)
            if m:
                return int(m.group(1)), int(m.group(2))
        return (None, None)

    # --------------------------------------------------------------------- #
    # Prompt construction
    # --------------------------------------------------------------------- #
    def _build_prompt(self, obs, position):
        """
        Assemble the prompt that will be sent to the language model.
        """
        # 1. short‑term episode record
        record_section = "Short‑term record (most recent steps):\n"
        if self.history:
            record_section += "\n".join(self.history[-10:]) + "\n"
        else:
            record_section += "(no steps yet)\n"

        # 2. memory entries – show rule + evidence (or full text)
        mem_entries = self.memory.get("entries", [])
        memory_section = "Relevant memory entries:\n"
        for entry in mem_entries:
            # Prefer rule + evidence; fall back to a generic text field.
            rule = entry.get("rule")
            evidence = entry.get("evidence_quote")
            if rule and evidence:
                memory_section += f"- Rule: {rule}\n  Evidence: {evidence}\n"
            elif entry.get("text"):
                memory_section += f"- {entry['text']}\n"
            else:
                # generic dump for safety
                memory_section += f"- {json.dumps(entry)}\n"

        # 3. current observation
        grid = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", len(self.history))
        feedback = obs.get("feedback", "")
        obs_section = (
            "Current observation:\n"
            f"Grid:\n{grid}\n"
            f"Inventory: {inventory}\n"
            f"Steps taken this episode: {steps}\n"
            f"Last world feedback: {feedback}\n"
        )

        # 4. planning request
        planning = (
            "Think about the situation:\n"
            f"- You are currently at position {position}.\n"
            f"- Your inventory contains {inventory}.\n"
            f"- You have taken {len(self.history)} actions so far.\n"
            "Consider which memory rules are applicable now and devise a short plan.\n"
            "End your response with a single action word (up, down, left, right, wait) on its own line.\n"
        )

        # Combine everything
        prompt = "\n".join([record_section, memory_section, obs_section, planning])
        return prompt

    # --------------------------------------------------------------------- #
    # Extract the final action word from the model's reply.
    # --------------------------------------------------------------------- #
    def _extract_action(self, reply):
        """
        Scan the reply from bottom to top and return the first line that matches
        one of the allowed actions.  If none is found, default to "wait".
        """
        lines = reply.strip().splitlines()
        for line in reversed(lines):
            token = line.strip().lower()
            if token in self.ACTIONS:
                return token
        # fallback
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API – called by the environment each step.
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide the next action based on the observation.
        """
        # 1. update short‑term record with current position and world feedback
        parsed = _parse_grid(obs)
        position = self._extract_position(parsed)
        feedback = obs.get("feedback", "")
        self.history.append(f"at {position} -> {feedback}")

        # 2. build prompt and query the model
        prompt = self._build_prompt(obs, position)
        self.model_calls += 1
        reply = self.model_fn(
            prompt,
            max_new_tokens=160,
            temperature=0.1,
        )

        # 3. parse the model's reply for the action word
        action = self._extract_action(reply)
        return action


def create_agent(model_fn, memory):
    """Factory function required by the evaluation harness."""
    return Agent(model_fn, memory)