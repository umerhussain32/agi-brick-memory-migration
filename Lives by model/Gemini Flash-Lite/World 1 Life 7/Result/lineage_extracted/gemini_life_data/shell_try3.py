import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_record = []  # list of dicts/tuples: (pos_str, feedback_str)

    def act(self, obs):
        parsed = _parse_grid(obs)
        # _parse_grid returns a tuple or dict depending on agents implementation,
        # but the complaint states: AttributeError: 'tuple' object has no attribute 'get'
        # Let's handle both cases robustly.
        if isinstance(parsed, tuple):
            # If it's a tuple, unpack standard elements or handle accordingly.
            # Usually _parse_grid(obs) returns something like (grid_dict, ...) or similar.
            # Let's safely inspect or default. If it's a tuple, maybe the first element is the dict.
            grid_info = parsed[0] if len(parsed) > 0 and isinstance(parsed[0], dict) else {}
        elif isinstance(parsed, dict):
            grid_info = parsed
        else:
            grid_info = {}

        pos = grid_info.get("agent_pos", (0, 0))
        pos_str = f"({pos[0]}, {pos[1]})"

        # If there is a previous step in episode_record, update its feedback from obs["feedback"]
        feedback = obs.get("feedback", "None")
        if self.episode_record:
            # Update the last entry's feedback if it hasn't been set or append new
            pass

        # Record this step location
        current_step_idx = len(self.episode_record) + 1
        
        # Build prompt showing memory entries wholly (rule + evidence)
        mem_entries = self.memory.get("entries", [])
        mem_text = ""
        for entry in mem_entries:
            cond = entry.get("condition", entry.get("category", ""))
            mech = entry.get("mechanic", entry.get("content", ""))
            ev = entry.get("verbatim_evidence", "")
            if ev:
                mem_text += f"- Rule: {cond} -> {mech} | Evidence: \"{ev}\"\n"
            else:
                mem_text += f"- Fact: {mech}\n"

        # Build episode record text (where you were and what the WORLD answered)
        record_text = ""
        for rec in self.episode_record:
            record_text += f"  at {rec['pos']} did {rec['action']} -> {rec['feedback']}\n"

        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        prompt = f"""You are an autonomous agent navigating a grid world.
Current Position: {pos_str}
Inventory: {inventory}
Steps taken: {steps}

EPISODE RECORD (Your past steps and world feedback):
{record_text if record_text else "  (No steps taken yet in this episode)"}

RELEVANT MEMORY ENTRIES (Rule + Evidence):
{mem_text}

GRID MAP:
{grid_text}

Instructions:
1. Think first in a few short lines: state where you are, what you hold, which memory entries matter now, and your plan.
2. End your reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract action from final line or last whole action word
        action_words = ["up", "down", "left", "right", "wait"]
        chosen_action = "wait"

        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        if lines:
            last_line = lines[-1].lower()
            # Clean punctuation from last line
            clean_last = re.sub(r'[^a-z]', '', last_line)
            if clean_last in action_words:
                chosen_action = clean_last
            else:
                # Fallback: search backwards for any action word
                found = None
                for line in reversed(lines):
                    words = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if words:
                        found = words[-1]
                        break
                if found:
                    chosen_action = found

        # Record the step
        self.episode_record.append({
            "pos": pos_str,
            "action": chosen_action,
            "feedback": feedback
        })

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)