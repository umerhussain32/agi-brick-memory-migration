# shell_v2.py
import re
import json
import collections
from agents import _parse_grid


class Agent:
    """
    An agent that decides a single movement action (up/down/left/right/wait)
    by prompting a language model on every step.
    """

    def __init__(self, model_fn, memory):
        """
        Store the model function and the migrated memory.
        Initialise bookkeeping structures.
        """
        self.model_fn = model_fn
        self.memory = memory            # expected to be a dict with an "entries" list
        self.record = []                # short‑term episode log (one line per step)
        self.model_calls = 0
        self.last_action = None         # action taken on the previous turn
        self.pos = None                 # current (x, y) position of the agent

    # --------------------------------------------------------------------- #
    # Helper methods
    # --------------------------------------------------------------------- #
    def _update_position(self, obs):
        """
        Use the provided _parse_grid to locate the player (marked with '@')
        and store it as self.pos.
        """
        parsed = _parse_grid(obs)          # the exact shape is defined by agents._parse_grid
        # We expect the parser to expose the player location under a key like 'player'
        # but we guard against missing data.
        if isinstance(parsed, dict) and 'player' in parsed:
            self.pos = parsed['player']
        else:
            # Fallback: scan the raw grid text for '@'
            grid_text = obs.get("grid", "")
            for y, line in enumerate(grid_text.splitlines()):
                x = line.find('@')
                if x != -1:
                    self.pos = (x, y)
                    break

    def _format_memory(self):
        """
        Return a string that lists every memory entry in full:
        rule together with its evidence quote.
        """
        lines = []
        for entry in self.memory.get("entries", []):
            rule = entry.get("rule", "").strip()
            evidence = entry.get("evidence_quote", "").strip()
            lines.append(f"- {rule} (evidence: {evidence})")
        return "\n".join(lines)

    def _build_prompt(self, obs):
        """
        Construct the prompt that will be sent to the language model.
        It contains:
          * current location and inventory,
          * short‑term record of the episode,
          * the full memory entries,
          * a short thinking request,
          * and finally a request for a single action word on the last line.
        """
        # Basic situational info
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", len(self.record))
        pos_str = f"({self.pos[0]}, {self.pos[1]})" if self.pos else "unknown"

        # Short‑term record (most recent first for readability)
        record_section = "\n".join(self.record[-10:])  # keep only the last few lines

        # Memory section
        memory_section = self._format_memory()

        prompt = f"""You are an autonomous explorer in a grid world.

Current position: {pos_str}
Inventory: {inventory}
Steps taken this episode: {steps}

Short‑term record (most recent steps):
{record_section if record_section else "(no record yet)"}

Memory entries you have learned (showing rule and evidence):
{memory_section if memory_section else "(no memory)"}

Think briefly about where you are, what you hold, which memory entries are relevant now,
and decide on a single safe move. Respond with exactly one action word on the final line.
The allowed actions are: up, down, left, right, wait.

Action:"""
        return prompt

    def _extract_action(self, response_text):
        """
        The model's reply should end with a single action word.
        We take the last non‑empty line, strip it and validate.
        """
        lines = [ln.strip() for ln in response_text.strip().splitlines() if ln.strip()]
        if not lines:
            return "wait"
        candidate = lines[-1].lower()
        if candidate in {"up", "down", "left", "right", "wait"}:
            return candidate
        # Fallback: search the whole text for a valid word
        for word in re.findall(r"\b(up|down|left|right|wait)\b", response_text, flags=re.IGNORECASE):
            return word.lower()
        return "wait"

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def act(self, obs):
        """
        Decide on an action given the current observation.
        This method:
          1. Updates internal position tracking.
          2. Appends the latest feedback to the short‑term record.
          3. Builds a prompt containing the record, memory and current state.
          4. Calls the language model.
          5. Parses and returns the chosen action.
        """
        # 1. Update position from the observation
        self._update_position(obs)

        # 2. Record the world feedback for this step
        feedback = obs.get("feedback", "")
        if self.pos is not None:
            self.record.append(f"at {self.pos} -> {feedback}")

        # 3. Build the prompt
        prompt = self._build_prompt(obs)

        # 4. Call the model
        self.model_calls += 1
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # 5. Extract the action word
        action = self._extract_action(response)

        # Store for possible future use
        self.last_action = action

        return action


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)