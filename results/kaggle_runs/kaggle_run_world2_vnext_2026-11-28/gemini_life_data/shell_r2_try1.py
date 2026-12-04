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

    def act(self, obs):
        # Parse grid to find current position '@'
        parsed = _parse_grid(obs)
        player_pos = None
        grid_lines = obs.get("grid", "").splitlines()
        for r_idx, row in enumerate(grid_lines):
            for c_idx, char in enumerate(row):
                if char == "@":
                    player_pos = (r_idx + 1, c_idx + 1)
                    break
            if player_pos:
                break
        if not player_pos:
            player_pos = (1, 1)

        feedback = obs.get("feedback", "None")
        if self.episode_record:
            # Update the last entry with the actual feedback received from this action
            last_pos, last_action, _ = self.episode_record[-1]
            self.episode_record[-1] = (last_pos, last_action, feedback)

        # Append new step placeholder
        self.episode_record.append((player_pos, None, "Pending"))

        # Format short-term record
        record_lines = []
        for pos, act_word, fb in self.episode_record[:-1]:
            record_lines.append(f"  at {pos} did {act_word} -> {fb}")
        record_str = "\n".join(record_lines) if record_lines else "  (No previous steps yet in this episode)"

        # Format whole memory entries
        memory_entries = self.memory.get("entries", [])
        memory_blocks = []
        for entry in memory_entries:
            if "source_id" in entry:
                memory_blocks.append(f"- ID: {entry.get('source_id')}, Content: {entry.get('content')}")
            else:
                memory_blocks.append(f"- ID: {entry.get('source_id')}, Text: {entry.get('text')}")
        memory_str = "\n".join(memory_blocks)

        inventory = obs.get("inventory", [])
        steps_count = obs.get("steps", 0)

        prompt = f"""You are an autonomous agent navigating a gridworld.
Current Position: {player_pos}
Inventory: {inventory}
Steps taken: {steps_count}
Grid:
{obs.get('grid', '')}

SHORT-TERM RECORD OF THIS EPISODE:
{record_str}

MIGRATED MEMORY ENTRIES (SHOWING ALL WHOLE):
{memory_str}

Instructions:
1. Think first in a few short lines: state where you are, what you hold, which memory entries matter now, and your plan.
2. End your reply with exactly one action word on the final line, alone. Valid actions: up, down, left, right, wait.
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract action from reply
        lines = [line.strip() for line in reply.strip().splitlines() if line.strip()]
        chosen_action = "wait"
        valid_actions = {"up", "down", "left", "right", "wait"}

        if lines:
            # Check last line first
            last_line = lines[-1].lower()
            words = re.findall(r'\b(up|down|left|right|wait)\b', last_line)
            if words:
                chosen_action = words[-1]
            else:
                # Search all lines backwards for a valid action word
                found = False
                for line in reversed(lines):
                    w_list = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if w_list:
                        chosen_action = w_list[-1]
                        found = True
                        break
                if not found:
                    chosen_action = "wait"

        # Record action for the current step
        if self.episode_record:
            p, _, f = self.episode_record[-1]
            self.episode_record[-1] = (p, chosen_action, f)

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)