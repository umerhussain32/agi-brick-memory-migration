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
        self.visited = set()
        self.last_pos = None

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        self.visited.add(pos)
        
        # safely read feedback without using .get() on obs
        feedback = obs["feedback"] if "feedback" in obs else "None"

        if self.episode_record:
            self.episode_record[-1]["world_answer"] = feedback

        self.episode_record.append({
            "pos": pos,
            "world_answer": None
        })

        record_lines = []
        for step in self.episode_record[:-1]:
            ans = step["world_answer"] or "None"
            record_lines.append(f"at {step['pos']} -> {ans}")
        record_str = "\n".join(record_lines[-30:]) if record_lines else "None"

        memory_lines = []
        entries = self.memory["entries"] if "entries" in self.memory else []
        for entry in entries:
            source_id = entry["source_id"] if "source_id" in entry else "unknown"
            content = entry["content"] if "content" in entry else ""
            memory_lines.append(f"[{source_id}] {content}")
        memory_str = "\n".join(memory_lines)

        inventory = obs["inventory"] if "inventory" in obs else []
        steps_taken = obs["steps"] if "steps" in obs else 0

        prompt = f"""You are navigating an environment to reach the exit efficiently. Avoid looping in place; head directly toward unexplored cells or interact with obstacles using collected items.
Current position: {pos}
Inventory: {inventory}
Steps taken: {steps_taken}
Feedback from last action: {feedback}
Visited cells count: {len(self.visited)}

Grid view:
{grid}

Recent episode record (position and world response):
{record_str}

All memory entries (whole):
{memory_str}

Instructions:
1. Think in a few short lines: state your current position, inventory, relevant memory entries (citing source_id or stating 'no entry applies'), target unvisited cell or objective, and your direct plan to move without wandering in circles.
2. If the world refused a move or blocked you, name the memory entry stating what is needed, or state plainly that no entry applies.
3. End your reply with exactly one action word on the final line alone: up, down, left, right, or wait.
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        action = "wait"
        if reply:
            lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
            if lines:
                last_line = lines[-1]
                words = re.findall(r'\b(up|down|left|right|wait)\b', last_line.lower())
                if words:
                    action = words[-1]

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)