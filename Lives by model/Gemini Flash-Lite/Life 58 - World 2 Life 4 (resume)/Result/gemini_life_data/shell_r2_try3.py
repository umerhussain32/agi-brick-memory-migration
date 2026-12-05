import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_record = []  # List of dicts/tuples: (pos, action, feedback) or similar string representation

    def act(self, obs):
        # Parse grid using provided function to locate self '@'
        parsed = _parse_grid(obs)
        # parsed typically contains player coordinates or grid dimensions. Let's find '@' in obs["grid"]
        grid_lines = obs["grid"].splitlines()
        pos = None
        for r_idx, line in enumerate(grid_lines):
            c_idx = line.find('@')
            if c_idx != -1:
                pos = (c_idx, r_idx)  # (x, y) or similar
                break
        if pos is None:
            pos = (0, 0)

        feedback = obs.get("feedback", "None")
        steps = obs.get("steps", 0)
        inventory = obs.get("inventory", [])

        # If we just finished a step (and have a previous action recorded without feedback), update it.
        # But wait, act() receives the *current* obs which contains the feedback for the *previous* action.
        if self.episode_record and len(self.episode_record) > 0:
            # Update the last entry with the received feedback if not already set
            last_entry = self.episode_record[-1]
            if last_entry["feedback"] is None:
                last_entry["feedback"] = feedback

        # Prepare prompt components
        # Rule 1: Short-term record of THIS episode: one short line per step - where you were and what the WORLD answered
        record_lines = []
        for entry in self.episode_record:
            record_lines.append(f"at {entry['pos']} did {entry['action']} -> {entry['feedback']}")
        record_str = "\n".join(record_lines) if record_lines else "No steps taken yet in this episode."

        # Rule 2 & 6: Show EVERY memory entry you were given, whole: its statement/rule AND its evidence, together.
        entries = self.memory.get("entries", [])
        memory_lines = []
        for e in entries:
            memory_lines.append(f"[{e.get('source_id', 'unknown')}] {e.get('content', '')}")
        memory_str = "\n".join(memory_lines) if memory_lines else "No memory entries."

        # Build prompt
        prompt = f"""You are an autonomous gridworld agent.
CURRENT STATUS:
- Position: {pos}
- Steps taken: {steps}
- Inventory: {inventory}
- Last World Feedback: {feedback}

EPISODE RECORD (My steps so far):
{record_str}

MIGRATED MEMORY ENTRIES (Given to you, show whole):
{memory_str}

INSTRUCTIONS:
1. Think first in a few short lines:
   - Where you are, what you hold, which memory entry matters now (state its source_id or say 'no entry applies'), and your plan.
   - If the world's previous answer surprised you, name which entry was wrong.
2. END the reply with exactly one action word on the final line, alone. Valid actions: up, down, left, right, wait.
"""

        # Call model
        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract action from reply
        # Rule 3: Take the action from the FINAL line's whole action word (else the LAST whole action word).
        lines = [line.strip() for line in reply.strip().splitlines() if line.strip()]
        chosen_action = "wait"
        
        valid_actions = {"up", "down", "left", "right", "wait"}
        
        # Check last line first
        if lines:
            last_line_tokens = re.findall(r'\b(up|down|left|right|wait)\b', lines[-1].lower())
            if last_line_tokens:
                chosen_action = last_line_tokens[-1]
            else:
                # Search all lines from bottom up for any valid action word
                found = False
                for line in reversed(lines):
                    tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if tokens:
                        chosen_action = tokens[-1]
                        found = True
                        break

        # Record this step (feedback will be populated on the next act() call when the world replies)
        self.episode_record.append({
            "pos": pos,
            "action": chosen_action,
            "feedback": None
        })

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)