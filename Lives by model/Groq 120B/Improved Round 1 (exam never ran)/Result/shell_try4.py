import json
import re
from collections import deque
from agents import _parse_grid


class Agent:
    def __init__(self, model_fn, memory):
        # store the model function and the long‑term memory
        self.model_fn = model_fn
        self.memory = memory

        # short‑term episode record (deque keeps order, unlimited size)
        self.history = deque()

        # count how many times we called the model
        self.model_calls = 0

        # last known player position (tuple of ints)
        self.position = None

    def _format_memory(self):
        """Return a string that contains every memory entry in full."""
        entries = self.memory.get("entries", [])
        lines = []
        for e in entries:
            # show the whole entry (rule + evidence) in a readable way
            rule = e.get("rule", "")
            evidence = e.get("evidence_quote", "")
            src = e.get("source_id", "")
            lines.append(f"[{src}] rule: {rule}  evidence: {evidence}")
        return "\n".join(lines)

    def _format_history(self):
        """Return the short‑term episode record as a multiline string."""
        return "\n".join(self.history)

    def act(self, obs):
        """
        Decide on an action given the current observation.
        The observation dict contains:
            - "grid": textual map (unused directly, we rely on _parse_grid)
            - "inventory": list of item strings
            - "steps": int
            - "feedback": the world’s last answer (string)
        """
        # ------------------------------------------------------------------
        # 1. Update position and short‑term record
        # ------------------------------------------------------------------
        parsed = _parse_grid(obs)          # expected to contain player location
        # _parse_grid may return a dict with a key like "player" or "you"
        # we try a few common possibilities safely
        if isinstance(parsed, dict):
            self.position = parsed.get("player") or parsed.get("you") or self.position
        # record the step (position + feedback)
        feedback = obs.get("feedback", "")
        pos_repr = f"{self.position}" if self.position is not None else "unknown"
        self.history.append(f"at {pos_repr} -> {feedback}")

        # ------------------------------------------------------------------
        # 2. Build the prompt for the language model
        # ------------------------------------------------------------------
        prompt_parts = []

        # a) short‑term record
        prompt_parts.append("Short‑term record of this episode:")
        prompt_parts.append(self._format_history())

        # b) relevant long‑term memory
        prompt_parts.append("\nRelevant memory entries:")
        prompt_parts.append(self._format_memory())

        # c) current observation details
        prompt_parts.append("\nCurrent observation:")
        prompt_parts.append(f"Inventory: {', '.join(obs.get('inventory', []))}")
        prompt_parts.append(f"Steps taken: {obs.get('steps', 0)}")
        prompt_parts.append(f"Last feedback: {feedback}")

        # d) planning instruction
        prompt_parts.append(
            "\nThink about where you are, what you hold, which memory entries matter now, "
            "and devise a short plan. End your reply with exactly one action word "
            "(up, down, left, right, wait) on the final line, alone."
        )

        prompt = "\n".join(prompt_parts)

        # ------------------------------------------------------------------
        # 3. Call the model
        # ------------------------------------------------------------------
        self.model_calls += 1
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # ------------------------------------------------------------------
        # 4. Extract the final action word
        # ------------------------------------------------------------------
        # split into lines, ignore empty trailing lines
        lines = [ln.strip() for ln in response.strip().splitlines() if ln.strip()]
        if not lines:
            # fallback – stay still
            return "wait"
        last_line = lines[-1].lower()
        # keep only the first word if the line contains extra text
        action = last_line.split()[0]

        # validate action
        if action not in {"up", "down", "left", "right", "wait"}:
            # if the model gave something unexpected, default to wait
            action = "wait"

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)