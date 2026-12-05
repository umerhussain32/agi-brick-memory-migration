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
        self.last_pos = None

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        self.visited.add(pos)
        
        feedback = obs["feedback"]
        if self.history:
            self.history.append((self.last_pos, feedback))
        self.last_pos = pos

        memory_entries = self.memory.get("entries", [])
        memory_str = json.dumps(memory_entries, indent=2)

        history_lines = []
        for p, f in self.history:
            history_lines.append(f"at {p} world answered: {f}")
        history_text = "\n".join(history_lines) if history_lines else "No previous steps yet."

        steps_count = obs["steps"]
        inventory = obs["inventory"]

        prompt = f"""You are navigating a maze.
Current position: {pos}
Inventory: {inventory}
Steps taken so far: {steps_count}
Feedback from last world action: {feedback}

Full Memory Entries (show all):
{memory_str}

Our Lived Record This Episode:
{history_text}

Instructions:
1. Think in a few short lines: state where you are, what you hold, name the source_id of the memory entry you are acting on (or say 'no entry applies'), and your spatial plan. If the world's answer surprised you, say which entry was wrong.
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