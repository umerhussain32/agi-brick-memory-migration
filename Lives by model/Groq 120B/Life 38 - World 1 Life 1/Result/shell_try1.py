# shell_v2.py
# -*- coding: utf-8 -*-

"""
Agent that interacts with a grid‑world by prompting a language model.
It keeps a short‑term episode record, timestamps observations, caches
light‑weight value estimates, and logs concise rationales for each
chosen action.

Only the following imports are allowed:
    re, json, collections, and `from agents import _parse_grid`
"""

import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    Core agent.

    Parameters
    ----------
    model_fn : callable
        Callable that accepts (prompt:str, max_new_tokens:int, temperature:float)
        and returns the model's raw text reply.
    memory : dict
        The migrated memory dictionary (contains a key ``"entries"``).
    """

    # --------------------------------------------------------------------- #
    # Construction
    # --------------------------------------------------------------------- #
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory

        # episode bookkeeping ------------------------------------------------
        self.step_counter = 0                     # acts as a timestamp
        self.episode_history = []                 # list of short‑term records
        self.rationale_log = []                   # list of dicts with rationales

        # lightweight memo‑cache (value estimates / transition stats) -------
        self.cache_capacity = 1024                # max number of cached entries
        self.value_cache = collections.OrderedDict()

        # model usage counter ------------------------------------------------
        self.model_calls = 0

        # allowed actions ----------------------------------------------------
        self.allowed_actions = {"up", "down", "left", "right", "wait"}

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide on a single action given the current observation.

        Parameters
        ----------
        obs : dict
            Must contain the keys ``grid`` (text map), ``inventory`` (list of
            strings), ``steps`` (int) and ``feedback`` (str).

        Returns
        -------
        action : str
            One of ``up``, ``down``, ``left``, ``right`` or ``wait``.
        """
        # -----------------------------------------------------------------
        # 1. Timestamp & parse observation
        # -----------------------------------------------------------------
        self.step_counter += 1
        timestamp = self.step_counter

        # parse the whole observation to obtain player position etc.
        parsed = _parse_grid(obs)                # assumed to return a dict
        player_pos = parsed.get("player", (None, None))

        # -----------------------------------------------------------------
        # 2. Update short‑term episode record (position + world feedback)
        # -----------------------------------------------------------------
        feedback = obs.get("feedback", "").strip()
        short_line = f"t{timestamp}: at {player_pos} -> {feedback}"
        self.episode_history.append(short_line)

        # -----------------------------------------------------------------
        # 3. Build the prompt for the language model
        # -----------------------------------------------------------------
        prompt = self._build_prompt(
            timestamp=timestamp,
            position=player_pos,
            inventory=obs.get("inventory", []),
            recent_history=self.episode_history[-10:],   # last few steps
        )

        # -----------------------------------------------------------------
        # 4. Query the model
        # -----------------------------------------------------------------
        reply = self.model_fn(
            prompt,
            max_new_tokens=160,
            temperature=0.1,
        )
        self.model_calls += 1

        # -----------------------------------------------------------------
        # 5. Extract the final action word
        # -----------------------------------------------------------------
        action = self._extract_action(reply)

        # -----------------------------------------------------------------
        # 6. Cache a dummy value estimate (illustrative – real logic can be added)
        # -----------------------------------------------------------------
        cache_key = (player_pos, tuple(sorted(obs.get("inventory", []))))
        self._update_cache(cache_key, {"timestamp": timestamp, "action": action})

        # -----------------------------------------------------------------
        # 7. Log rationale (everything before the final action line)
        # -----------------------------------------------------------------
        rationale = self._extract_rationale(reply)
        self.rationale_log.append({
            "step": timestamp,
            "position": player_pos,
            "inventory": obs.get("inventory", []),
            "action": action,
            "rationale": rationale,
        })

        return action

    # --------------------------------------------------------------------- #
    # Helper methods
    # --------------------------------------------------------------------- #
    def _build_prompt(self, timestamp, position, inventory, recent_history):
        """
        Assemble the prompt that will be sent to the language model.
        """
        lines = []

        # Header – current situation
        lines.append(f"Step {timestamp}. You are at {position}.")
        lines.append(f"Inventory: {', '.join(inventory) if inventory else 'empty'}.")
        lines.append("")

        # Short‑term episode record (show whole lines)
        lines.append("Recent episode record:")
        lines.extend(recent_history)
        lines.append("")

        # Memory entries – show full rule + evidence
        lines.append("Relevant memory entries (full statements):")
        for entry in self.memory.get("entries", []):
            # Only include entries that have a ``rule`` field (skip pure facts)
            if "rule" in entry:
                rule = entry.get("rule", "").strip()
                evidence = entry.get("evidence_quote", "").strip()
                lines.append(f"- Rule: {rule}")
                lines.append(f"  Evidence: {evidence}")
        lines.append("")

        # Planning request
        lines.append("Think about where you are, what you hold, which rules apply,")
        lines.append("and devise a short plan for the next move.")
        lines.append("Finally, output ONLY ONE action word (up/down/left/right/wait) on the last line.")
        lines.append("")  # ensure a blank line before the model writes

        return "\n".join(lines)

    def _extract_action(self, reply):
        """
        Return the last line that is a single allowed action word.
        If none is found, default to ``wait``.
        """
        # split into lines, strip whitespace
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        # search from the end
        for line in reversed(lines):
            if line.lower() in self.allowed_actions:
                return line.lower()
        # fallback
        return "wait"

    def _extract_rationale(self, reply):
        """
        Return everything in the reply except the final action line.
        """
        lines = reply.strip().splitlines()
        if not lines:
            return ""
        # remove trailing empty lines
        while lines and not lines[-1].strip():
            lines.pop()
        # if the last line is an action, drop it
        if lines and lines[-1].strip().lower() in self.allowed_actions:
            lines = lines[:-1]
        return "\n".join(lines).strip()

    def _update_cache(self, key, value):
        """
        Insert or update a cache entry and evict the oldest if over capacity.
        """
        if key in self.value_cache:
            # move to end (most recent)
            self.value_cache.move_to_end(key)
        self.value_cache[key] = value
        if len(self.value_cache) > self.cache_capacity:
            # pop the oldest entry
            self.value_cache.popitem(last=False)


def create_agent(model_fn, memory):
    """
    Factory function required by the interface.
    """
    return Agent(model_fn, memory)