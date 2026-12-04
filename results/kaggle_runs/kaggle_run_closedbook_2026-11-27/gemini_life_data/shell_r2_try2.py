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
        parsed = _parse_grid(obs)
        # parsed typically contains player position or we can find @ in grid
        grid_lines = obs.get("grid", "").splitlines()
        pos = "(unknown)"
        for r_idx, line in enumerate(grid_lines):
            c_idx = line.find("@")
            if c_idx != -1:
                pos = f"({c_idx + 1}, {r_idx + 1})"
                break

        feedback = obs.get("feedback", "None")
        if self.episode_record and feedback != "None":
            # update last record's feedback if needed or append new step
            pass
        
        # If this is not the first turn, record the last step result
        # Actually, obs["feedback"] gives the result of our PREVIOUS action.
        # But wait, on step 0, feedback is usually None or initial.
        # Let's track: each time act() is called, we are at pos. The PREVIOUS action resulted in obs["feedback"].
        if len(self.episode_record) > 0:
            # We can update the last entry's feedback with obs["feedback"]
            last_pos, _ = self.episode_record[-1]
            self.episode_record[-1] = (last_pos, feedback)
        
        # Add current position as a new step placeholder
        self.episode_record.append((pos, "pending"))

        # Build prompt showing the episode record WHOLE
        record_text = ""
        for i, (p, f) in enumerate(self.episode_record[:-1]):
            record_text += f"  at {p} -> {f}\n"
        # Current position
        record_text += f"  at {pos} -> current position\n"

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

        prompt = f"""You are an autonomous agent navigating a grid.
CURRENT STATE:
- Position: {pos}
- Inventory: {inventory}
- Steps taken: {steps}
- Last feedback: {feedback}

EPISODE RECORD SO FAR:
{record_text}

RELEVANT MEMORIES:
{memory_text}

INSTRUCTIONS:
1. Think in a few short lines: state where you are, what you hold, which memory entries matter now, and your plan.
2. End your reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).

Think and act:
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the last line (or final whole action word)
        valid_actions = {"up", "down", "left", "right", "wait"}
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