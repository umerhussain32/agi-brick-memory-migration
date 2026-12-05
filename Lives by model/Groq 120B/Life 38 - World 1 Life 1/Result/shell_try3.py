# shell_v2.py
# ------------------------------------------------------------
# Agent that talks to a language model to decide actions in a
# grid‑world.  It keeps a short‑term episode record, a tiny
# memo‑cache for value estimates and transition statistics,
# timestamps every observation and logs a short rationale for
# each decision.
# ------------------------------------------------------------

import re
import json
from collections import OrderedDict
from agents import _parse_grid  # provided by the environment


class Agent:
    # --------------------------------------------------------
    # Construction
    # --------------------------------------------------------
    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict containing a list under the key "entries"
        """
        self.model_fn = model_fn
        self.memory = memory

        # bookkeeping
        self.model_calls = 0          # how many times we called the LM
        self.step_counter = 0        # simple timestamp (1,2,3,…)

        # short‑term episode record – list of dicts
        self.history = []            # each entry: {step, pos, feedback, action, rationale}

        # lightweight memo‑caches (LRU style)
        self.cache_capacity = 500    # max number of cached items
        self.value_cache = OrderedDict()          # key: (state, action) -> value estimate
        self.transition_stats = OrderedDict()     # key: (state, action) -> {next_state: count}

    # --------------------------------------------------------
    # Helper: locate the player '@' in the textual grid
    # --------------------------------------------------------
    @staticmethod
    def _find_you(grid_text):
        """
        Returns (row, col) with 0‑based indices where '@' appears.
        If not found, returns (None, None).
        """
        for r, line in enumerate(grid_text.splitlines()):
            c = line.find('@')
            if c != -1:
                return (r, c)
        return (None, None)

    # --------------------------------------------------------
    # Helper: build a hashable representation of the current state
    # --------------------------------------------------------
    @staticmethod
    def _state_key(pos, inventory):
        """
        pos       : (row, col) tuple or (None,None)
        inventory : list of strings
        Returns a hashable tuple that can be used as a dict key.
        """
        inv_key = tuple(sorted(inventory))   # order‑independent
        return (pos, inv_key)

    # --------------------------------------------------------
    # Core: decide an action given the observation
    # --------------------------------------------------------
    def act(self, obs):
        """
        obs is a dict with keys:
            - "grid"       : multiline string map, '@' marks the agent
            - "inventory" : list of plain strings (e.g. ["b"])
            - "steps"     : total steps taken so far (unused here)
            - "feedback"  : the world's last textual answer
        Returns one of: up, down, left, right, wait
        """
        # ------------------------------------------------------------------
        # 1️⃣  Timestamp, parse position, record feedback
        # ------------------------------------------------------------------
        self.step_counter += 1
        step_id = self.step_counter

        # position – try the helper first; fall back to _parse_grid if needed
        pos = self._find_you(obs.get("grid", ""))
        if pos == (None, None):
            # _parse_grid is expected to return a dict with a 'you' entry
            parsed = _parse_grid(obs)
            pos = parsed.get("you", (None, None))

        feedback = obs.get("feedback", "").strip()

        # store a minimal record (action & rationale will be filled later)
        self.history.append({
            "step": step_id,
            "pos": pos,
            "feedback": feedback,
            "action": None,
            "rationale": None,
        })

        # ------------------------------------------------------------------
        # 2️⃣  Assemble the prompt for the language model
        # ------------------------------------------------------------------
        # short‑term episode snippet (last 5 steps)
        recent = self.history[-5:]
        episode_lines = []
        for entry in recent:
            r, c = entry["pos"]
            loc = f"({r},{c})" if r is not None else "(?,?)"
            episode_lines.append(
                f"Step {entry['step']} at {loc}: {entry['feedback']}"
            )
        episode_snippet = "\n".join(episode_lines)

        # full memory dump (rules + evidence)
        mem_lines = []
        for ent in self.memory.get("entries", []):
            # each entry may have a rule/evidence or just a fact text
            rule = ent.get("rule")
            evidence = ent.get("evidence_quote") or ent.get("text")
            if rule and evidence:
                mem_lines.append(f"Rule: {rule}\nEvidence: {evidence}")
            elif rule:
                mem_lines.append(f"Rule: {rule}")
            elif evidence:
                mem_lines.append(f"Fact: {evidence}")
        memory_blob = "\n\n".join(mem_lines)

        # inventory string
        inv_str = ", ".join(obs.get("inventory", [])) or "nothing"

        # prompt template
        prompt = f"""You are a decision‑making agent in a grid world.
Current position: ({pos[0]},{pos[1]})
Inventory: {inv_str}
Steps taken this episode: {step_id}
Recent observations:
{episode_snippet}

Relevant knowledge you have learned (rules and facts):
{memory_blob}

Think carefully about the situation, the rules that apply now, and a short reason for your move.
Finally, output ONLY ONE action word (up, down, left, right, wait) on the last line.
"""

        # ------------------------------------------------------------------
        # 3️⃣  Query the language model
        # ------------------------------------------------------------------
        response = self.model_fn(
            prompt,
            max_new_tokens=160,
            temperature=0.1,
        )
        self.model_calls += 1

        # ------------------------------------------------------------------
        # 4️⃣  Extract the final action word
        # ------------------------------------------------------------------
        # take the last non‑empty line
        lines = [ln.strip() for ln in response.splitlines() if ln.strip()]
        if not lines:
            raise ValueError("Model returned empty response")
        candidate = lines[-1].lower()
        allowed = {"up", "down", "left", "right", "wait"}
        if candidate not in allowed:
            # fallback: search backwards for a valid token
            for ln in reversed(lines):
                token = ln.lower()
                if token in allowed:
                    candidate = token
                    break
            else:
                raise ValueError(f"Model did not produce a valid action: {candidate}")

        action = candidate

        # ------------------------------------------------------------------
        # 5️⃣  Log rationale (everything except the final line)
        # ------------------------------------------------------------------
        rationale = "\n".join(lines[:-1]).strip()
        self.history[-1]["action"] = action
        self.history[-1]["rationale"] = rationale

        # ------------------------------------------------------------------
        # 6️⃣  Update memo‑caches
        # ------------------------------------------------------------------
        state_key = self._state_key(pos, obs.get("inventory", []))
        cache_key = (state_key, action)

        # value cache – store a dummy estimate (could be refined later)
        if cache_key not in self.value_cache:
            self.value_cache[cache_key] = 0.0  # placeholder
            # enforce LRU size limit
            if len(self.value_cache) > self.cache_capacity:
                self.value_cache.popitem(last=False)

        # transition statistics – we don't know the next state yet,
        # but we can note that this (state,action) pair was attempted.
        if cache_key not in self.transition_stats:
            self.transition_stats[cache_key] = {}
        # placeholder for "unknown" next state
        unknown_key = ("?", "?")
        self.transition_stats[cache_key][unknown_key] = (
            self.transition_stats[cache_key].get(unknown_key, 0) + 1
        )
        if len(self.transition_stats) > self.cache_capacity:
            self.transition_stats.popitem(last=False)

        # ------------------------------------------------------------------
        # 7️⃣  Return the chosen action
        # ------------------------------------------------------------------
        return action


# ------------------------------------------------------------
# Factory function required by the evaluation harness
# ------------------------------------------------------------
def create_agent(model_fn, memory):
    return Agent(model_fn, memory)