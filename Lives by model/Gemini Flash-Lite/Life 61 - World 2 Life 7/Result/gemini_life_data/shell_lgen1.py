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
        grid, pos = _parse_grid(obs)
        self.visited.add(pos)
        
        feedback = obs["feedback"]
        self.history.append((pos, feedback))

        memory_entries = self.memory["entries"]
        memory_lines = []
        for entry in memory_entries:
            memory_lines.append(f"source_id: {entry.get('source_id')}, summary: {entry.get('summary', '')}, audit_mark: {entry.get('audit_mark', '')}, quote: {entry.get('quote', '')}, content: {entry.get('content', '')}")
        memory_str = "\n".join(memory_lines)

        history_lines = []
        for p, f in self.history:
            history_lines.append(f"at {p} did action -> {f}")
        history_text = "\n".join(history_lines)

        prompt = f"""You are an autonomous spatial agent navigating a map.
Current Grid:
{grid}
Current Position: {pos}
Inventory: {obs["inventory"]}
Steps taken: {obs["steps"]}
Feedback from last world action: {feedback}

Full Memory Entries (Whole):
{memory_str}

Our Lived Record This Episode (positions and world answers):
{history_text}

Instructions:
1. Think in a few short lines: state where you are, what inventory you hold, name the memory entry you are acting on (or say 'no entry applies'), and your deliberate spatial plan. If the world's answer surprised you, name which entry was wrong.
2. End your reply with exactly one action word on the final line, alone (up/down/left/right/wait).
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        action = "wait"
        lines = [line.strip() for line in reply.splitlines() if line.strip()]
        if lines:
            final_line = lines[-1]
            cleaned = re.sub(r'[^a-zA-Z]', '', final_line).lower()
            if cleaned in ["up", "down", "left", "right", "wait"]:
                action = cleaned
            else:
                for line in reversed(lines):
                    cleaned_line = re.sub(r'[^a-zA-Z]', '', line).lower()
                    if cleaned_line in ["up", "down", "left", "right", "wait"]:
                        action = cleaned_line
                        break

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)