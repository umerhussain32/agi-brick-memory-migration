# shell_v2.py
# ------------------------------------------------------------
# Agent that talks to a language model (model_fn) to decide actions
# in a grid‑world.  It keeps a short‑term episode record, a tiny
# memo‑cache, transition statistics and timestamps each step.
# ------------------------------------------------------------

import re
import json
import collections
from agents import _parse_grid  # provided by the environment


class Agent:
    # --------------------------------------------------------
    # Construction
    # --------------------------------------------------------
    def __init__(self, model_fn, memory):
        """
        model_fn : callable(prompt:str, max_new_tokens:int, temperature:float) -> str
        memory   : dict with a key "entries" containing the migrated memory
        """
        self.model_fn = model_fn
        self.memory = memory or {"entries": []}

        # episode bookkeeping
        self.step_counter = 0                     # acts as a timestamp
        self.episode_log = []                     # list of short‑term record strings
        self.rationale_log = []                   # rationales produced by the model

        # lightweight memo‑cache for value estimates (LRU)
        self.value_cache = collections.OrderedDict()
        self.cache_capacity = 500                 # adjustable

        # transition statistics: (pos, action) -> count
        self.transition_stats = {}

        # count how many times we called the model
        self.model_calls = 0

    # --------------------------------------------------------
    # Helper: parse observation and obtain player position
    # --------------------------------------------------------
    def _get_player_pos(self, obs):
        """
        Returns (row, col) of the player.
        Tries the parser first; if it returns a tuple, use it.
        Otherwise falls back to scanning the grid text for '@'.
        """
        try:
            parsed = _parse_grid(obs)            # may return dict or tuple
        except Exception:
            parsed = None

        # The parser in the original environment returns a dict with a "player" key.
        if isinstance(parsed, dict) and "player" in parsed:
            pos = parsed["player"]
            if isinstance(pos, (list, tuple)) and len(pos) == 2:
                return tuple(pos)

        # If parser gave us a tuple directly (old bug), use it.
        if isinstance(parsed, (list, tuple)) and len(parsed) == 2:
            return tuple(parsed)

        # Fallback: scan the grid text.
        grid = obs.get("grid", "")
        for r, line in enumerate(grid.splitlines()):
            c = line.find("@")
            if c != -1:
                return (r, c)

        # Unknown – return placeholder
        return (None, None)

    # --------------------------------------------------------
    # Helper: build the prompt for the language model
    # --------------------------------------------------------
    def _build_prompt(self, obs, pos):
        """
        Constructs a prompt that:
        * tells the model where it is and what it holds,
        * shows the short‑term episode record,
        * shows the whole memory entries (rule + evidence),
        * asks the model to think and finally output ONE action word.
        """
        # Basic state description
        inventory = ", ".join(obs.get("inventory", [])) or "nothing"
        steps = self.step_counter
        prompt_parts = [
            f"You are at position {pos}.",
            f"You are carrying: {inventory}.",
            f"You have taken {steps} step{'s' if steps != 1 else ''} so far.",
            "",
            "Recent episode record (your position and the world's feedback):",
        ]

        # Show the whole short‑term record (all lines)
        if self.episode_log:
            prompt_parts.extend(self.episode_log)
        else:
            prompt_parts.append("(no previous steps)")

        prompt_parts.append("")
        prompt_parts.append("Memory entries (full rule and evidence):")

        # Show every memory entry in full – rule + evidence (or text for facts)
        for entry in self.memory.get("entries", []):
            if "rule" in entry and "evidence_quote" in entry:
                prompt_parts.append(f"- Rule: {entry['rule']}")
                prompt_parts.append(f"  Evidence: {entry['evidence_quote']}")
            elif "text" in entry:
                prompt_parts.append(f"- Fact: {entry['text']}")
            else:
                # generic fallback
                prompt_parts.append(f"- {json.dumps(entry)}")

        prompt_parts.append("")
        prompt_parts.append(
            "Think about where you are, what you hold, which memory entries matter now, "
            "and devise a short plan for the next move."
        )
        prompt_parts.append(
            "Finally, output exactly one action word (up, down, left, right, wait) on the "
            "last line by itself."
        )

        return "\n".join(prompt_parts)

    # --------------------------------------------------------
    # Helper: extract the final action word from model reply
    # --------------------------------------------------------
    def _extract_action(self, reply):
        """
        Takes the raw reply string, returns one of the allowed actions.
        If extraction fails, defaults to 'wait'.
        """
        allowed = {"up", "down", "left", "right", "wait"}
        lines = [ln.strip() for ln in reply.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        # keep only the first word if there are extra tokens
        candidate = candidate.split()[0]
        return candidate if candidate in allowed else "wait"

    # --------------------------------------------------------
    # Core method called by the environment
    # --------------------------------------------------------
    def act(self, obs):
        """
        obs : dict with keys "grid", "inventory", "steps", "feedback"
        Returns one of: up, down, left, right, wait
        """
        # ------------------------------------------------------------------
        # 1. Update internal timestamps and episode record
        # ------------------------------------------------------------------
        self.step_counter += 1
        pos = self._get_player_pos(obs)

        # Record short‑term line: where we were and what the world said
        feedback = obs.get("feedback", "").replace("\n", " ").strip()
        record_line = f"Step {self.step_counter}: at {pos} -> {feedback}"
        self.episode_log.append(record_line)

        # Keep the episode log reasonably short (optional)
        if len(self.episode_log) > 50:
            self.episode_log = self.episode_log[-50:]

        # ------------------------------------------------------------------
        # 2. Build prompt for the language model
        # ------------------------------------------------------------------
        prompt = self._build_prompt(obs, pos)

        # ------------------------------------------------------------------
        # 3. Call the model
        # ------------------------------------------------------------------
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Store the whole reply as rationale (for transparency)
        self.rationale_log.append(reply)

        # ------------------------------------------------------------------
        # 4. Extract the chosen action
        # ------------------------------------------------------------------
        action = self._extract_action(reply)

        # ------------------------------------------------------------------
        # 5. Update memo‑cache (value estimate placeholder) and transition stats
        # ------------------------------------------------------------------
        # Simple placeholder value: negative of step count (encourage shorter paths)
        cache_key = (pos, action)
        if cache_key in self.value_cache:
            # move to end to mark as recently used
            self.value_cache.move_to_end(cache_key)
        else:
            # store a dummy value; in a real agent this would be a Q‑value
            self.value_cache[cache_key] = -self.step_counter
            if len(self.value_cache) > self.cache_capacity:
                self.value_cache.popitem(last=False)  # evict oldest

        # Transition statistics
        trans_key = (pos, action)
        self.transition_stats[trans_key] = self.transition_stats.get(trans_key, 0) + 1

        # ------------------------------------------------------------------
        # 6. Return the action word
        # ------------------------------------------------------------------
        return action


# ------------------------------------------------------------
# Factory function required by the framework
# ------------------------------------------------------------
def create_agent(model_fn, memory):
    return Agent(model_fn, memory)