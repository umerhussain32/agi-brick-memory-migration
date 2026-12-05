import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_history = []
        self.last_pos = None

    def _find_my_position(self, grid_text):
        lines = grid_text.splitlines()
        for r, line in enumerate(lines):
            for c, char in enumerate(line):
                if char == '@':
                    return (r, c)
        return None

    def act(self, obs):
        grid = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "None")

        current_pos = self._find_my_position(grid)
        if self.last_pos is not None and feedback != "None":
            # Record previous step result
            pass
        
        # Build history log string
        history_str = "\n".join(self.episode_history[-15:]) if self.episode_history else "No steps taken yet."

        # Format memory entries fully (rule + quote)
        memory_entries = self.memory.get("entries", [])
        memory_lines = []
        for entry in memory_entries:
            rule = entry.get("action_rule") or entry.get("fact_text") or ""
            quote = entry.get("quote", "")
            if rule and quote:
                memory_lines.append(f"- Rule: {rule} | Evidence quote: \"{quote}\"")
            elif rule:
                memory_lines.append(f"- Fact: {rule}")
        memory_str = "\n".join(memory_lines) if memory_lines else "No memory entries."

        prompt = f"""You are an autonomous agent navigating a grid.
Current Position: {current_pos}
Inventory: {inventory}
Steps taken in episode: {len(self.episode_history)}
Last World Feedback: {feedback}

Grid Map:
{grid}

Episode History (where you were and what the world answered):
{history_str}

Available Memory:
{memory_str}

Instructions:
1. Think first in a few short lines: state your current location, what you hold, which memory entries matter now, and your detailed plan.
2. END the reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract action from final line or last whole action word
        action = "wait"
        lines = [line.strip() for line in reply.strip().splitlines() if line.strip()]
        valid_actions = {"up", "down", "left", "right", "wait"}
        
        if lines:
            # Check the last line first
            last_line_tokens = re.findall(r'\b(up|down|left|right|wait)\b', lines[-1].lower())
            if last_line_tokens:
                action = last_line_tokens[-1]
            else:
                # Search backwards through all lines for any valid action word
                found = False
                for line in reversed(lines):
                    tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if tokens:
                        action = tokens[-1]
                        found = True
                        break

        # Log this step
        pos_str = str(current_pos) if current_pos else "unknown"
        self.episode_history.append(f"at {pos_str} did {action} -> {feedback}")
        self.last_pos = current_pos

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)