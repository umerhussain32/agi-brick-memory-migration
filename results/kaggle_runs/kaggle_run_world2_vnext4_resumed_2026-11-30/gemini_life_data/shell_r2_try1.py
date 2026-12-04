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
        self.last_pos = None

    def act(self, obs):
        # Parse grid to find our position (@)
        parsed = _parse_grid(obs)
        current_pos = parsed.get("agent", (0, 0))
        
        feedback = obs.get("feedback", "None")
        
        # If we have a previous position and feedback, record the step
        if self.last_pos is not None and len(self.episode_record) > 0:
            # Update the last record entry with the feedback we just received
            # Format: at (x, y) did action -> feedback
            last_entry = self.episode_record[-1]
            self.episode_record[-1] = f"{last_entry} -> {feedback}"

        # Get inventory and steps
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)
        grid_text = obs.get("grid", "")

        # Format memory entries completely per Rule 2 and Rule 6
        memory_entries = self.memory.get("entries", [])
        memory_str = ""
        for m in memory_entries:
            sid = m.get("source_id", "unknown")
            content = m.get("content", "")
            memory_str.endswith
            memory_str += f"- [{sid}] {content}\n"

        # Format episode record for the prompt per Rule 1
        record_str = "\n".join([f"  {r}" for r in self.episode_record]) if self.episode_record else "  (No steps taken yet in this episode)"

        # Build prompt
        prompt = f"""You are an autonomous agent navigating a grid world.
Current position: {current_pos}
Inventory: {inventory}
Steps taken: {steps}

GRID MAP:
{grid_text}

EPISODE RECORD SO FAR (Rule 1):
{record_str}

AVAILABLE MEMORY ENTRIES (Rule 2 & 6):
{memory_str}

INSTRUCTIONS:
1. Think in a few short lines: state where you are, what you hold, which memory entry (source_id) you are acting on (or 'no entry applies'), and your plan. If surprised by the world, name the wrong entry.
2. END the reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract action from the last line
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        action = "wait"
        valid_actions = {"up", "down", "left", "right", "wait"}
        
        # Search from the end for a valid action word
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                action = tokens[-1]
                break

        # Save record of this step (position and action attempted)
        self.last_pos = current_pos
        self.episode_record.append(f"at {current_pos} did {action}")

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)