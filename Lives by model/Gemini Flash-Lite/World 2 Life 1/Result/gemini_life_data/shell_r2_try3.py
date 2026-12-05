import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_record = []
        self.last_action = None
        self.last_position = None

    def act(self, obs):
        parsed = _parse_grid(obs)
        grid_lines = obs.get("grid", "").splitlines()
        
        current_pos = None
        for r_idx, line in enumerate(grid_lines):
            c_idx = line.find("@")
            if c_idx != -1:
                current_pos = (c_idx, r_idx)
                break

        feedback = obs.get("feedback", "None")
        if self.last_position is not None and self.last_action is not None:
            self.episode_record.append(f"at {self.last_position} did {self.last_action} -> {feedback}")
        self.last_position = current_pos

        memory_entries = self.memory.get("entries", [])
        memory_str = "\n".join([f"- ID: {e.get('source_id', 'unk')} | Content: {e.get('content', e.get('text', ''))}" for e in memory_entries])
        record_str = "\n".join(self.episode_record[-25:]) if self.episode_record else "No steps taken yet."

        steps_count = len(self.episode_record)
        inventory = obs.get("inventory", [])

        prompt = f"""You are navigating a grid world. Avoid wandering in circles or repeating failed moves (like walls). Do not use 'wait' unless completely stuck; prefer exploring unvisited directions (up, down, left, right).
Current Position: {current_pos}
Inventory: {inventory}
Steps counted from your own record: {steps_count}
Last Feedback: {feedback}

Your Own Lived Record (Episode History):
{record_str}

All Migrated Memory Entries (Must show whole):
{memory_str}

Grid:
{obs.get("grid", "")}

Think step by step in a few short lines:
1. Where you are, what you hold, and cells visited so far.
2. Which memory entries matter now.
3. Your plan to avoid walls/loops and reach the objective.
End your reply with exactly one action word on the final line, alone (up/down/left/right)."""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        lines = [l.strip() for l in reply.strip().splitlines() if l.strip()]
        action = "right"
        if lines:
            valid_actions = {"up", "down", "left", "right"}
            for line in reversed(lines):
                # Search for valid action words, ignoring wait to force progression
                words = re.findall(r'\b(up|down|left|right)\b', line.lower())
                if words:
                    action = words[-1]
                    break

        self.last_action = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)