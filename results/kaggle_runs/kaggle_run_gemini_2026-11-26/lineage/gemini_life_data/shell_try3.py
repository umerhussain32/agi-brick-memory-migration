import re
import json
from collections import defaultdict
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.history = []
        self.last_pos = None

    def act(self, obs):
        parsed = _parse_grid(obs)
        cur_pos = parsed.get("player")
        if cur_pos:
            self.last_pos = cur_pos

        feedback = obs.get("feedback", "None")
        if self.history and self.last_pos:
            # Update the last history entry with actual feedback if needed, 
            # or append the new step observation.
            pass

        # Construct short history snippet
        history_lines = []
        for h in self.history[-15:]:
            history_lines.append(f"at {h['pos']} did {h['action']} -> {h['feedback']}")
        history_str = "\n".join(history_lines) if history_lines else "None yet."

        # Format memory entries completely with statement and evidence
        memory_entries = self.memory.get("entries", [])
        mem_lines = []
        for m in memory_entries:
            if "rule" in m and "content" in m:
                mem_lines.findall = f"- Rule: {m['rule']} | Evidence/Content: {m['content']}"
                mem_lines.append(f"- Rule: {m['rule']} | Evidence/Content: {m['content']}")
            elif "text" in m:
                mem_lines.append(f"- Fact: {m['text']}")
        mem_str = "\n".join(mem_lines[:20])

        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        prompt = f"""You are navigating a grid.
Current Position: {cur_pos}
Inventory: {inventory}
Steps taken: {steps}
Last Feedback: {feedback}

Recent History:
{history_str}

Memory Entries (Rule & Evidence):
{mem_str}

Grid View:
{grid_text}

Think in a few short lines: where you are, what you hold, which memory entries matter now, and your plan.
End your reply with exactly one action word on the final line, alone (up/down/left/right/wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the last line or trailing words
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        action = "wait"
        if lines:
            last_line = lines[-1]
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', last_line.lower())
            if tokens:
                action = tokens[-1]
            else:
                # Fallback search in all lines from bottom up
                found = None
                for l in reversed(lines):
                    t = re.findall(r'\b(up|down|left|right|wait)\b', l.lower())
                    if t:
                        found = t[-1]
                        break
                if found:
                    action = found

        # Record this step
        self.history.append({
            "pos": cur_pos,
            "action": action,
            "feedback": feedback
        })

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)