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
        self.current_pos = None
        self.last_action = None

    def act(self, obs):
        feedback = obs.get("feedback", "None")
        steps = obs.get("steps", 0)
        inventory = obs.get("inventory", [])
        
        parsed = _parse_grid(obs)
        if isinstance(parsed, dict) and "agent_pos" in parsed:
            self.current_pos = parsed["agent_pos"]
        else:
            grid_text = obs.get("grid", "")
            lines = grid_text.splitlines()
            self.current_pos = (0, 0)
            for r_idx, line in enumerate(lines):
                if '@' in line:
                    self.current_pos = (r_idx, line.index('@'))
                    break

        if steps > 0 and feedback != "None" and self.last_action is not None:
            self.episode_record.append((self.current_pos, self.last_action, feedback))

        record_lines = []
        for pos, act_word, fb in self.episode_record:
            record_lines.append(f"  at {pos} after doing {act_word} -> {fb}")
        record_text = "\n".join(record_lines) if record_lines else "  (No previous steps yet)"

        memory_entries = self.memory.get("entries", [])
        memory_text = ""
        for entry in memory_entries:
            memory_text += f"- [{entry.get('source_id')}] {entry.get('content')}\n"

        prompt = f"""You are an intelligent agent exploring a grid world.
Current Position: {self.current_pos}
Inventory: {inventory}
Steps taken in this episode (from obs): {steps}
Last Feedback from World: {feedback}

EPISODE RECORD (where you were, action taken, and world response):
{record_text}

MIGRATED MEMORY (you must show EVERY entry whole, do not omit any):
{memory_text}

INSTRUCTIONS:
1. Think in a few short lines: state your current position, what you hold, which memory entry you are acting on (or say 'no entry applies'), if any entry was wrong, and your 3-step lookahead plan to avoid loops and tunnel vision.
2. END your reply with exactly one action word on the final line, alone. Choose from: up, down, left, right, wait.
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        action = "wait"
        if reply:
            lines = [l.strip() for l in reply.strip().splitlines() if l.strip()]
            if lines:
                last_line = lines[-1]
                words = re.findall(r'\b(up|down|left|right|wait)\b', last_line, re.IGNORECASE)
                if words:
                    action = words[-1].lower()
                else:
                    for l in reversed(lines):
                        w = re.findall(r'\b(up|down|left|right|wait)\b', l, re.IGNORECASE)
                        if w:
                            action = w[-1].lower()
                            break

        self.last_action = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)