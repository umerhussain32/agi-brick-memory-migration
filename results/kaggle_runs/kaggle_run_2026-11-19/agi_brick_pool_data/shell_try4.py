# shell_v2.py
import re
import json
import collections
from agents import _parse_grid

_ALLOWED_ACTIONS = {"up", "down", "left", "right", "wait"}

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

    def _format_history(self):
        """Return the short‑term record as a multiline string."""
        if not self.history:
            return "(no steps yet)"
        return "\n".join(self.history)

    def _format_memory(self):
        """Return all memory entries (rule + evidence) as a multiline string."""
        lines = []
        for entry in self.memory.get("entries", []):
            rule = entry.get("rule", "").strip()
            evidence = entry.get("evidence_quote", "").strip()
            if rule or evidence:
                lines.append(f"Rule: {rule}\nEvidence: {evidence}")
        return "\n\n".join(lines) if lines else "(no memory entries)"

    def _extract_action(self, reply: str) -> str:
        """
        The model's reply should end with a single action word on its own line.
        If that is not found, fall back to the last line that matches an allowed action.
        """
        # split into lines, strip whitespace
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        # check from the end backwards
        for line in reversed(lines):
            low = line.lower()
            if low in _ALLOWED_ACTIONS:
                return low
        # as a last resort, search anywhere in the text
        match = re.search(r"\b(up|down|left|right|wait)\b", reply, re.IGNORECASE)
        return match.group(1).lower() if match else "wait"

    def act(self, obs):
        """
        obs: dict with keys "grid" (text map, '@' marks you),
                     "inventory" (list of strings),
                     "steps" (int),
                     "feedback" (str) – the world's last answer.
        Returns one of: up, down, left, right, wait
        """
        # ------------------------------------------------------------------
        # 1. Determine current position using the provided parser.
        # ------------------------------------------------------------------
        try:
            parsed = _parse_grid(obs)          # expected to contain 'player'
            pos = parsed.get("player", (None, None))
        except Exception:
            # fallback: locate '@' in the raw grid text
            grid_lines = obs.get("grid", "").splitlines()
            pos = (None, None)
            for y, line in enumerate(grid_lines):
                x = line.find("@")
                if x != -1:
                    pos = (x, y)
                    break

        # ------------------------------------------------------------------
        # 2. Record this step (position + world feedback) in short‑term memory.
        # ------------------------------------------------------------------
        feedback = obs.get("feedback", "")
        self.history.append(f"at {pos} -> {feedback}")

        # ------------------------------------------------------------------
        # 3. Build the prompt for the language model.
        # ------------------------------------------------------------------
        inventory = obs.get("inventory", [])
        steps_taken = len(self.history)

        prompt_parts = [
            "You are an agent navigating a grid world.",
            f"Current position: {pos}",
            f"Inventory: {inventory}",
            f"Steps taken in this episode: {steps_taken}",
            "",
            "Short‑term record (your recent steps and the world's responses):",
            self._format_history(),
            "",
            "Relevant memory entries (rule and supporting evidence):",
            self._format_memory(),
            "",
            "Think about where you are, what you hold, which memory entries are relevant now,",
            "and devise a short plan for the next move.",
            "",
            "Provide your answer with the plan (if any) and end the reply with exactly one",
            "action word on the final line, alone."
        ]
        prompt = "\n".join(prompt_parts)

        # ------------------------------------------------------------------
        # 4. Query the model.
        # ------------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 5. Extract the action word.
        # ------------------------------------------------------------------
        action = self._extract_action(reply)
        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)