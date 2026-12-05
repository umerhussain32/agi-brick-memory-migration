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
        self.last_position = None

    def act(self, obs):
        parsed = _parse_grid(obs)
        grid_lines = obs.get("grid", "").splitlines()
        
        # Find current position (@)
        current_pos = None
        for r_idx, line in enumerate(grid_lines):
            c_idx = line.find("@")
            if c_idx != -1:
                current_pos = (c_idx, r_idx)
                break

        feedback = obs.get("feedback", "None")
        if self.last_position is not None and feedback != "None":
            self.episode_record.append(f"at {self.last_position} did action -> {feedback}")
        self.last_position = current_pos

        # Build prompt
        memory_entries = self.memory.get("entries", [])
        memory_str = "\n".join([f"- ID: {e.get('source_id', 'unk')} | Content: {e.get('content', e.get('text', ''))}" for e in memory_entries])
        record_str = "\n".join(self.episode_record[-15:]) if self.episode_record else "No steps taken yet."

        steps_count = obs.get("steps", len(self.episode_record))
        inventory = obs.get("inventory", [])

        prompt = f"""You are navigating a grid world.
Current Position: {current_pos}
Inventory: {inventory}
Steps recorded in this episode: {steps_count}
Last Feedback: {feedback}

Recent Episode Record:
{record_str}

All Migrated Memory Entries (Must show whole):
{memory_str}

Grid:
{obs.get("grid", "")}

Think step by step in a few short lines:
1. Where you are and what you hold.
2. Which memory entries matter now.
3. Your plan.
End your reply with exactly one action word on the final line, alone (up/down/left/right/wait)."""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract action from the final line
        lines = [l.strip() for l in reply.strip().splitlines() if l.strip()]
        action = "wait"
        if lines:
            # Check the last line first, or scan backwards for a valid action word
            valid_actions = {"up", "down", "left", "right", "wait"}
            for line in reversed(lines):
                words = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                if words:
                    action = words[-1]
                    break

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)