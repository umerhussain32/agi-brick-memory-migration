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
        self.visited = set()

    def act(self, obs):
        grid_text, pos = _parse_grid(obs)
        self.visited.add(pos)
        
        feedback = obs.get("feedback", "None")
        if self.history:
            self.history.append((pos, feedback))
        else:
            self.history.append((pos, feedback))

        memory_entries = self.memory.get("entries", [])
        memory_str = json.dumps(memory_entries, indent=2)

        history_lines = []
        for p, f in self.history:
            history_lines.append(f"at {p} world answered: {f}")
        history_text = "\n".join(history_lines)

        prompt = f"""You are an autonomous spatial agent navigating a map.
Current Position: {pos}
Inventory: {obs.get("inventory", [])}
Steps taken: {obs.get("steps", 0)}
Feedback from last world action: {feedback}

Full Memory Entries:
{memory_str}

Our Lived Record This Episode:
{history_text}

Instructions:
1. Think in a few short lines: state where you are, what inventory you hold, which memory entries matter now, and your deliberate spatial plan.
2. End your reply with exactly one action word on the final line, alone (up/down/left/right/wait).
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        action = "wait"
        lines = [line.strip() for line in reply.splitlines() if line.strip()]
        for line in reversed(lines):
            cleaned = re.sub(r'[^a-zA-Z]', '', line).lower()
            if cleaned in ["up", "down", "left", "right", "wait"]:
                action = cleaned
                break

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)