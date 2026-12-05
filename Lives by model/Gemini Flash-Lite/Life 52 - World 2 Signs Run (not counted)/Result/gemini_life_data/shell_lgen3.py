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

    def act(self, obs):
        parsed = _parse_grid(obs)
        grid_lines = obs.get("grid", "").splitlines()
        pos = "(unknown)"
        for r_idx, line in enumerate(grid_lines):
            c_idx = line.find("@")
            if c_idx != -1:
                pos = f"({c_idx + 1}, {r_idx + 1})"
                break

        feedback = obs.get("feedback", "None")

        # Update the latest episode record with the world's actual feedback
        if self.episode_record:
            last_pos, last_act, _ = self.episode_record[-1]
            self.episode_record[-1] = (last_pos, last_act, feedback)

        # Build prompt showing the episode record WHOLE
        record_text = ""
        for p, a, f in self.episode_record:
            record_text += f"  at {p} did {a} -> {f}\n"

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

        # Count total visited cells and steps directly from our own record
        visited_coords = set([p for p, a, f in self.episode_record])
        cells_visited_count = len(visited_coords)
        total_recorded_steps = len(self.episode_record)

        prompt = f"""You are an autonomous agent navigating a grid.
CURRENT STATE:
- Position: {pos}
- Inventory: {inventory}
- Steps taken (from observation): {steps}
- Steps recorded by self: {total_recorded_steps}
- Unique cells visited: {cells_visited_count}
- Last feedback: {feedback}

EPISODE RECORD SO FAR:
{record_text}

RELEVANT MEMORIES:
{memory_text}

INSTRUCTIONS:
1. Think in a few short lines: state where you are, what you hold, which memory entries matter now, and your plan. Avoid walking in circles or repeating past positions; check your episode record to explore unvisited pathways and make forward progress efficiently.
2. End your reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).

Think and act:
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the last line (or final whole action word)
        action = "wait"
        for line in reversed(reply.strip().splitlines()):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                action = tokens[-1]
                break

        # Record this new action taken from current position with a pending feedback placeholder
        self.episode_record.append((pos, action, "pending"))

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)