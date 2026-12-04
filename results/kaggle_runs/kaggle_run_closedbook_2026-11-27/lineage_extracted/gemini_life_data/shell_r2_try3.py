import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_record = []  # list of tuples: (pos_str, feedback_str)

    def act(self, obs):
        grid_lines = obs.get("grid", "").splitlines()
        pos = "(unknown)"
        for r_idx, line in enumerate(grid_lines):
            c_idx = line.find("@")
            if c_idx != -1:
                pos = f"({c_idx + 1}, {r_idx + 1})"
                break

        feedback = obs.get("feedback", "None")
        
        # If we have a previous step recorded, update its feedback with the world's current answer
        if len(self.episode_record) > 0:
            last_pos, _ = self.episode_record[-1]
            self.episode_record[-1] = (last_pos, feedback)
        
        # Append current position as a new pending step
        self.episode_record.append((pos, "pending"))

        # Build prompt showing the episode record WHOLE
        record_text = ""
        for i, (p, f) in enumerate(self.episode_record):
            record_text += f"  at {p} -> {f}\n"

        # Format memories whole (statement/rule + evidence)
        memory_text = ""
        entries = self.memory.get("entries", [])
        for entry in entries:
            if "details" in entry:
                d = entry["details"]
                rule = d.get("rule", "")
                evidence = d.get("evidence_quote", "")
                memory_text += f"- Rule: {rule} | Evidence: {evidence}\n"
            elif "content" in entry:
                memory_text += f"- Fact: {entry['content']}\n"

        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        prompt = f"""You are an autonomous agent navigating a grid. Avoid oscillating back and forth between the same cells. Explore systematically away from visited dead ends.
CURRENT STATE:
- Position: {pos}
- Inventory: {inventory}
- Steps taken: {steps}
- Last feedback: {feedback}

GRID MAP:
{obs.get("grid", "")}

EPISODE RECORD SO FAR:
{record_text}

RELEVANT MEMORIES:
{memory_text}

INSTRUCTIONS:
1. Think in a few short lines: state where you are, what you hold, which memory entries matter now, and your non-repetitive movement plan.
2. End your reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).

Think and act:
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the last line (or final whole action word)
        lines = [l.strip() for l in reply.strip().splitlines() if l.strip()]
        
        action = "wait"
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                action = tokens[-1]
                break

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)