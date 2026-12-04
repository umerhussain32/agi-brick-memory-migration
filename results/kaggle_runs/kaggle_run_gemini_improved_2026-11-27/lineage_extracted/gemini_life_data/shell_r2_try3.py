import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.history = []

    def act(self, obs):
        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "None")

        # Track our position from the grid if available
        current_pos = "unknown"
        lines = grid_text.splitlines()
        for r_idx, line in enumerate(lines):
            if "@" in line:
                c_idx = line.index("@")
                current_pos = f"({c_idx}, {r_idx})"
                break

        # Record this step if we have previous history context
        if len(self.history) > 0 and feedback != "None":
            # Update the last entry with the actual feedback received
            last_pos, last_action, _ = self.history[-1]
            self.history[-1] = (last_pos, last_action, feedback)

        # Append current state for the next turn
        # We store (position, action_placeholder, feedback_placeholder)
        self.history.append((current_pos, None, None))

        # Build prompt using our history and memory entries with whole evidence
        record_lines = []
        for h_pos, h_act, h_fb in self.history[:-1]:
            if h_act and h_fb:
                record_lines.append(f"  at {h_pos} did {h_act} -> {h_fb}")

        memory_snippets = []
        if isinstance(self.memory, dict) and "entries" in self.memory:
            for entry in self.memory["entries"]:
                content = entry.get("content", entry.get("text", ""))
                evidence = entry.get("evidence_quote", "")
                if evidence:
                    memory_snippets.append(f"- Rule/Fact: {content} (Evidence: \"{evidence}\")")
                else:
                    memory_snippets.append(f"- Fact: {content}")

        mem_text = "\n".join(memory_snippets[:10]) # Keep memory lightweight
        rec_text = "\n".join(record_lines[-15:]) # Keep recent history short

        prompt = f"""You are an intelligent agent exploring a grid.
Current Position: {current_pos}
Inventory: {inventory}
Steps taken: {steps}
Last Feedback: {feedback}

Grid:
{grid_text}

Relevant Memory (Rules and Evidence):
{mem_text}

Recent Lived Steps:
{rec_text}

Think first in a few short lines:
1. Where you are and what you hold.
2. Which memory entries matter now.
3. Your strategic plan.
End your reply with exactly one action word on the final line, alone, choosing from: up, down, left, right, wait.
"""

        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Parse action from the final line or last valid word
        action = "wait"
        valid_actions = {"up", "down", "left", "right", "wait"}
        
        lines_resp = [l.strip() for l in response.strip().splitlines() if l.strip()]
        if lines_resp:
            last_line = lines_resp[-1].lower()
            # Clean punctuation
            last_word = re.sub(r'[^a-z]', '', last_line)
            if last_word in valid_actions:
                action = last_word
            else:
                # Search backwards for any valid action word
                found = False
                for line in reversed(lines_resp):
                    words = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if words:
                        action = words[-1]
                        found = True
                        break
                if not found:
                    action = "wait"

        # Save action in current history entry
        if self.history:
            p, _, _ = self.history[-1]
            self.history[-1] = (p, action, None)

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)