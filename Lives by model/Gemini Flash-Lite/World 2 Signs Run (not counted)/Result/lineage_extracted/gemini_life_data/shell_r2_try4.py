import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_record = []  # list of tuples: (pos_str, action_str, feedback_str)
        self.last_action = None

    def act(self, obs):
        grid_lines = obs.get("grid", "").splitlines()
        pos = "(unknown)"
        for r_idx, line in enumerate(grid_lines):
            c_idx = line.find("@")
            if c_idx != -1:
                pos = f"({c_idx + 1}, {r_idx + 1})"
                break

        feedback = obs.get("feedback", "None")

        # If we have a previous action, record the completed step (pos before/after, action, feedback)
        if self.last_action is not None and self.episode_record:
            # Update the last entry's feedback
            last_pos, last_act, _ = self.episode_record[-1]
            self.episode_record[-1] = (last_pos, last_act, feedback)

        # Add current position with pending action/feedback
        # Wait, rule 1: "one short line per step - where you were and what the WORLD answered (obs['feedback']), not the word you said."
        # Let's format episode record precisely as required: "at {pos} -> {feedback}"
        if self.last_action is not None:
            # We just completed a step, so let's log where we *were* or where we *are* paired with feedback.
            # Looking at successful life record format:
            # "  at (2, 1) did right -> You move."
            pass

        # Let's maintain episode_record as list of tuples: (pos_str, feedback_str) representing completed steps.
        # When act() is called at step t:
        # obs["feedback"] is the result of the action taken at step t-1.
        if len(self.episode_record) > 0 and feedback != "None":
            # The last recorded entry was waiting for feedback
            p, f = self.episode_record[-1]
            if f == "pending":
                self.episode_record[-1] = (p, feedback)

        # Append current position as pending
        self.episode_record.append((pos, "pending"))

        # Build prompt showing the episode record WHOLE
        record_text = ""
        # All except the last pending one
        for p, f in self.episode_record[:-1]:
            record_text += f"  at {p} -> {f}\n"
        if len(self.episode_record) > 0:
            p, f = self.episode_record[-1]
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

        # Let's also include grid text so the model has spatial awareness
        grid_text = obs.get("grid", "")

        prompt = f"""You are an autonomous agent navigating a grid. Avoid repeating wall collisions or walking in circles. Explore systematically.

CURRENT STATE:
- Position: {pos}
- Inventory: {inventory}
- Steps taken: {steps}
- Last feedback: {feedback}

GRID MAP (@ is you):
{grid_text}

EPISODE RECORD SO FAR:
{record_text}

RELEVANT MEMORIES (Statement & Evidence):
{memory_text}

INSTRUCTIONS:
1. Think in a few short lines: state where you are, what you hold, which memory entries matter now, and your plan to explore unvisited areas or reach goals.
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

        self.last_action = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)