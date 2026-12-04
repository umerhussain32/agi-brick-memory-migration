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
        self.visited_cells = set()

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

        if current_pos is not None:
            self.visited_cells.add(current_pos)

        feedback = obs.get("feedback", "None")
        if self.last_position is not None and feedback != "None":
            self.episode_record.append(f"at {self.last_position} did action -> {feedback}")
        self.last_position = current_pos

        # Build prompt showing ALL memory entries whole (Rule 2 & 6)
        memory_entries = self.memory.get("entries", [])
        memory_str = "\n".join([f"- ID: {e.get('source_id', 'unk')} | Content: {e.get('content', e.get('text', ''))}" for e in memory_entries])
        record_str = "\n".join(self.episode_record) if self.episode_record else "No steps taken yet."

        steps_count = len(self.episode_record)
        unique_visited_count = len(self.visited_cells)
        inventory = obs.get("inventory", [])

        prompt = f"""You are navigating a grid world. Avoid endless looping, track your steps closely, and make direct progress.
Current Position: {current_pos}
Inventory: {inventory}
Steps recorded in this episode: {steps_count}
Unique cells visited (counted from your own record/tracking): {unique_visited_count}
Last Feedback: {feedback}

Complete Episode Record:
{record_str}

All Migrated Memory Entries (Must show whole):
{memory_str}

Grid:
{obs.get("grid", "")}

Think step by step in a few short lines:
1. Where you are and what you hold.
2. Which memory entries matter now.
3. Your plan to avoid loops and make progress.
End your reply with exactly one action word on the final line, alone (up/down/left/right/wait)."""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract action from the final line following rigorous parsing
        lines = [l.strip() for l in reply.strip().splitlines() if l.strip()]
        action = "wait"
        if lines:
            last_line = lines[-1]
            words = re.findall(r'\b(up|down|left|right|wait)\b', last_line.lower())
            if words:
                action = words[-1]
            else:
                for line in reversed(lines):
                    words = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if words:
                        action = words[-1]
                        break

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)