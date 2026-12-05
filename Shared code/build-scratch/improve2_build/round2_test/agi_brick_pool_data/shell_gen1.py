import re
import json
import collections
from agents import _parse_grid


class Agent:
    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   dict with a key "entries" containing a list of memory dicts
        """
        self.model_fn = model_fn
        self.memory = memory
        self.history = []          # short‑term episode record
        self.model_calls = 0

    # --------------------------------------------------------------------- #
    # Helper: locate the player on the grid
    # --------------------------------------------------------------------- #
    def _get_position(self, obs):
        """
        Return (row, col) of the player.
        Uses _parse_grid if it returns a dict with a "player" key,
        otherwise falls back to scanning the grid text for '@'.
        """
        try:
            parsed = _parse_grid(obs)
        except Exception:
            parsed = None

        pos = None
        if isinstance(parsed, dict):
            pos = parsed.get("player")

        if not pos:
            grid = obs.get("grid", "")
            for r, line in enumerate(grid.splitlines()):
                c = line.find("@")
                if c != -1:
                    pos = (r, c)
                    break

        # default – should never happen but keeps the code safe
        if not pos:
            pos = (0, 0)
        return pos

    # --------------------------------------------------------------------- #
    # Helper: build the prompt sent to the language model
    # --------------------------------------------------------------------- #
    def _build_prompt(self, obs, pos):
        # recent short‑term record (last 10 steps)
        recent = "\n".join(self.history[-10:]) or "(no history yet)"

        # full memory entries (rule + evidence)
        mem_parts = []
        for entry in self.memory.get("entries", []):
            rule = entry.get("rule", "").strip()
            evidence = entry.get("evidence_quote", "").strip()
            if rule or evidence:
                mem_parts.append(f"Rule: {rule}\nEvidence: {evidence}")
        memory_text = "\n\n".join(mem_parts) or "(no memory entries)"

        # current observable state
        inventory = ", ".join(obs.get("inventory", [])) or "(empty)"
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "").strip() or "(no feedback yet)"
        grid = obs.get("grid", "").strip()

        prompt = f"""You are an agent navigating a grid world.

Current position: {pos}
Inventory: {inventory}
Steps taken: {steps}
World feedback: {feedback}

Recent episode record:
{recent}

Memory entries (rule + evidence):
{memory_text}

Grid view:
{grid}

Think about where you are, what you hold, and which memory entries are relevant now.
Form a brief plan, then output exactly one action word (up, down, left, right, wait) on the final line alone."""
        return prompt

    # --------------------------------------------------------------------- #
    # Main interface required by the specification
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide on an action given the latest observation.
        Returns one of: up, down, left, right, wait
        """
        # record where we are and what the world just said
        pos = self._get_position(obs)
        feedback = obs.get("feedback", "")
        self.history.append(f"at {pos} -> {feedback}")

        # build prompt and query the model
        prompt = self._build_prompt(obs, pos)
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # extract the last non‑empty line; it should be the action word
        lines = [ln.strip() for ln in response.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"   # safe fallback

        candidate = lines[-1].lower()
        if candidate not in {"up", "down", "left", "right", "wait"}:
            # look backwards for the first valid action word
            for ln in reversed(lines):
                w = ln.lower()
                if w in {"up", "down", "left", "right", "wait"}:
                    candidate = w
                    break
            else:
                candidate = "wait"

        return candidate


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)