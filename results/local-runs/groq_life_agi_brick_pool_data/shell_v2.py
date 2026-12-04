# shell_v2.py
# -*- coding: utf-8 -*-

"""
A lightweight agent body for a grid‑world environment.

The agent keeps a short‑term episode record, timestamps observations,
maintains a tiny memo‑cache for value estimates, and logs concise
rationales for each chosen action.  It builds a prompt that includes
the episode record, the full migrated memory, and the current
observation, asks the language model to think and finish with a single
action word (up, down, left, right, wait) on the last line, and returns
that action.
"""

import re
import json
import collections
from agents import _parse_grid  # provided by the environment


class Agent:
    """Agent that queries a language‑model mind to decide actions."""

    # --------------------------------------------------------------------- #
    # Construction
    # --------------------------------------------------------------------- #
    def __init__(self, model_fn, memory):
        """
        Parameters
        ----------
        model_fn : callable
            Callable that takes (prompt:str, max_new_tokens:int,
            temperature:float) and returns the model's text reply.
        memory : dict
            The migrated memory dictionary (contains a key "entries").
        """
        self.model_fn = model_fn
        self.memory = memory

        # episode‑level bookkeeping
        self.step_counter = 0                     # timestamps observations
        self.history = []                         # short‑term record lines
        self.rationale_log = []                   # (step, rationale) pairs

        # tiny memo‑cache for value estimates / transition stats
        self._cache = collections.OrderedDict()   # key → value
        self._cache_capacity = 200                # evict oldest when full

        # count how many times we called the model
        self.model_calls = 0

    # --------------------------------------------------------------------- #
    # Helper utilities
    # --------------------------------------------------------------------- #
    @staticmethod
    def _find_player(grid_text):
        """Return (row, col) of '@' in the grid text (0‑based)."""
        for r, line in enumerate(grid_text.splitlines()):
            c = line.find('@')
            if c != -1:
                return r, c
        return None, None

    def _update_cache(self, key, value):
        """Insert into LRU cache, evicting oldest if over capacity."""
        if key in self._cache:
            # move to end (most recent)
            self._cache.move_to_end(key)
        self._cache[key] = value
        if len(self._cache) > self._cache_capacity:
            self._cache.popitem(last=False)

    def _make_prompt(self, obs):
        """Construct the prompt sent to the language model."""
        # -----------------------------------------------------------------
        # 1. short‑term record
        # -----------------------------------------------------------------
        record_section = "Short‑term record (most recent first):\n"
        # show at most last 20 steps to keep prompt short
        recent = self.history[-20:][::-1]
        for line in recent:
            record_section += f"- {line}\n"

        # -----------------------------------------------------------------
        # 2. migrated memory (full rule + evidence)
        # -----------------------------------------------------------------
        mem_section = "Relevant memory entries (full rule and evidence):\n"
        for entry in self.memory.get("entries", []):
            # Only include entries that have a 'rule' field (skip pure facts)
            if "rule" in entry:
                rule = entry["rule"]
                evidence = entry.get("evidence_quote", "")
                mem_section += f"* Rule: {rule}\n  Evidence: {evidence}\n"

        # -----------------------------------------------------------------
        # 3. current observation details
        # -----------------------------------------------------------------
        grid = obs.get("grid", "")
        inv = obs.get("inventory", [])
        feedback = obs.get("feedback", "")
        steps = obs.get("steps", self.step_counter)

        # player position
        pr, pc = self._find_player(grid)
        pos_str = f"({pr}, {pc})" if pr is not None else "unknown"

        obs_section = (
            "Current observation:\n"
            f"- Position: {pos_str}\n"
            f"- Inventory: {json.dumps(inv)}\n"
            f"- Steps taken this level: {steps}\n"
            f"- Last world feedback: {feedback}\n"
            "- Grid view:\n"
        )
        # indent grid for readability
        for line in grid.splitlines():
            obs_section += f"  {line}\n"

        # -----------------------------------------------------------------
        # 4. ask the model to think and act
        # -----------------------------------------------------------------
        instruction = (
            "\nThink about where you are, what you hold, which memory rules are "
            "relevant now, and devise a short plan.  End your reply with a single "
            "action word (up, down, left, right, wait) on the last line, alone.\n"
        )

        prompt = (
            record_section + "\n"
            + mem_section + "\n"
            + obs_section + "\n"
            + instruction
        )
        return prompt

    # --------------------------------------------------------------------- #
    # Main interaction
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide on the next action given the latest observation.

        Parameters
        ----------
        obs : dict
            Observation dictionary with keys:
            - "grid" (str): textual map, '@' marks the agent.
            - "inventory" (list of str)
            - "steps" (int)
            - "feedback" (str): world's last answer.

        Returns
        -------
        action : str
            One of: up, down, left, right, wait
        """
        # -----------------------------------------------------------------
        # timestamp & record this step
        # -----------------------------------------------------------------
        self.step_counter += 1
        pr, pc = self._find_player(obs.get("grid", ""))
        pos = f"({pr}, {pc})" if pr is not None else "unknown"
        feedback = obs.get("feedback", "")
        record_line = f"t{self.step_counter}: at {pos} -> {feedback}"
        self.history.append(record_line)

        # -----------------------------------------------------------------
        # optional: use cache for a dummy value estimate (illustrative)
        # -----------------------------------------------------------------
        cache_key = (pos, tuple(sorted(obs.get("inventory", []))))
        if cache_key in self._cache:
            # we have a cached estimate; just retrieve it (no real use here)
            _ = self._cache[cache_key]
        else:
            # placeholder estimate – could be a heuristic later
            estimate = {"value": 0}
            self._update_cache(cache_key, estimate)

        # -----------------------------------------------------------------
        # build prompt and query the model
        # -----------------------------------------------------------------
        prompt = self._make_prompt(obs)
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # -----------------------------------------------------------------
        # parse the model's reply: last non‑empty line is the action
        # -----------------------------------------------------------------
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        if not lines:
            chosen_action = "wait"
            rationale = "No reply received."
        else:
            chosen_action = lines[-1].lower()
            rationale = "\n".join(lines[:-1]) if len(lines) > 1 else ""

        # validate action
        if chosen_action not in {"up", "down", "left", "right", "wait"}:
            # fallback to wait if model gave something unexpected
            chosen_action = "wait"
            rationale = (rationale + "\n" if rationale else "") + (
                f"Invalid action '{chosen_action}' received; defaulting to wait."
            )

        # -----------------------------------------------------------------
        # log rationale with timestamp
        # -----------------------------------------------------------------
        self.rationale_log.append(
            (self.step_counter, rationale.strip() or "No explicit rationale.")
        )

        return chosen_action


def create_agent(model_fn, memory):
    """Factory function required by the evaluation harness."""
    return Agent(model_fn, memory)