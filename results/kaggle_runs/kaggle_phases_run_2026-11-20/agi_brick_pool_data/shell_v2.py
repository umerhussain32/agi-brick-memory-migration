# shell_v2.py
# -*- coding: utf-8 -*-

import re
import json
import collections
from agents import _parse_grid

# ----------------------------------------------------------------------
# Helper utilities
# ----------------------------------------------------------------------
def _safe_parse_grid(obs):
    """
    _parse_grid may return a dict or a tuple (grid_info, extra).
    This helper normalises the result to a dict containing at least
    a "player" entry (x, y) and an "items" mapping.
    """
    parsed = _parse_grid(obs)
    # If a tuple is returned, assume the first element is the dict we need
    if isinstance(parsed, tuple):
        parsed = parsed[0]
    # Ensure we have a dict; otherwise fall back to empty dict
    if not isinstance(parsed, dict):
        parsed = {}
    return parsed


def _extract_position(parsed):
    """
    Return the player's (row, col) as a tuple.
    If not found, return (None, None).
    """
    return parsed.get("player", (None, None))


def _format_memory(memory):
    """
    Turn the memory dict (as supplied to the shell) into a readable block.
    Each entry is shown in full – rule + evidence or fact text.
    """
    lines = []
    for entry in memory.get("entries", []):
        if "rule" in entry:
            # rule entry
            rule = entry.get("rule", "").strip()
            evidence = entry.get("evidence_quote", "").strip()
            lines.append(f"Rule: {rule}  Evidence: {evidence}")
        elif "text" in entry:
            # fact entry
            lines.append(f"Fact: {entry.get('text', '').strip()}")
        else:
            # generic fallback
            lines.append(json.dumps(entry, ensure_ascii=False))
    return "\n".join(lines)


def _pick_action_from_reply(reply):
    """
    The model's reply may contain many lines.
    The required action is the last non‑empty line that consists of a single
    word from the allowed set.
    """
    allowed = {"up", "down", "left", "right", "wait"}
    for line in reversed(reply.strip().splitlines()):
        word = line.strip().lower()
        if word in allowed:
            return word
    # fallback
    return "wait"


# ----------------------------------------------------------------------
# Agent implementation
# ----------------------------------------------------------------------
class Agent:
    def __init__(self, model_fn, memory):
        """
        model_fn: callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory:   dict containing a list under the key "entries"
        """
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

        # episode‑specific state
        self.history = []          # list of short‑term record strings
        self.pos = (None, None)    # current (row, col)
        self.inventory = []        # list of item strings

    def _record_step(self, obs):
        """
        Update internal short‑term record using the current observation.
        The record line contains the position after the last action and the
        world's feedback for that action.
        """
        parsed = _safe_parse_grid(obs)
        self.pos = _extract_position(parsed)

        # keep inventory up‑to‑date (the environment supplies the full list)
        self.inventory = list(obs.get("inventory", []))

        feedback = obs.get("feedback", "").strip()
        record_line = f"at {self.pos} -> {feedback}"
        self.history.append(record_line)

    def _build_prompt(self, obs):
        """
        Construct the prompt sent to the language model.
        """
        # ensure the latest step is recorded before we ask for the next action
        self._record_step(obs)

        # short‑term history (most recent 10 lines for brevity)
        recent_history = "\n".join(self.history[-10:])

        # full memory dump (rules + facts)
        memory_block = _format_memory(self.memory)

        # current observable state
        grid_text = obs.get("grid", "")
        steps = obs.get("steps", 0)
        inventory = ", ".join(self.inventory) if self.inventory else "none"

        prompt = f"""You are in a grid‑world. Your current position is {self.pos}.
Inventory: {inventory}
Steps taken so far: {steps}
Grid view:
{grid_text}

Recent history (position and world feedback):
{recent_history}

Relevant memory entries:
{memory_block}

Think about where you are, what you hold, which memories are relevant now,
and decide on a short plan. Finally, on a line by itself, write one action
word from the set [up, down, left, right, wait] that you will take next."""
        return prompt

    def act(self, obs):
        """
        Given the latest observation, decide on the next action.
        Returns one of: up, down, left, right, wait
        """
        prompt = self._build_prompt(obs)

        # call the model
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # extract the action
        action = _pick_action_from_reply(reply)

        # optional lightweight audit (store prediction vs feedback)
        # (not required by the spec but useful for future self‑analysis)
        # Here we simply keep the last prediction in history for reference.
        self.history.append(f"predicted action: {action}")

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)