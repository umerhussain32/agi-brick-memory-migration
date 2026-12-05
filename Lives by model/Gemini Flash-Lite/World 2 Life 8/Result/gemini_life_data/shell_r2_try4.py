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
        
        # Note: obs does not have .get() per instructions, but let's check keys safely or use direct access if guaranteed, 
        # wait, the interface instruction says: "It carries NOTHING else... never call .get() on it."
        # Ah, rule warning: "never call .get() on it." Let's use direct indexing or standard dict access.
        feedback = obs["feedback"]

        if self.episode_record:
            self.episode_record[-1]["world_answer"] = feedback

        self.episode_record.append({
            "pos": pos,
            "world_answer": None
        })

        record_lines = []
        for step in self.episode_record[:-1]:
            ans = step["world_answer"] if step["world_answer"] is not None else "None"
            record_lines.append(f"at {step['pos']} -> {ans}")
        record_str = "\n".join(record_lines[-20:]) if record_lines else "None"

        memory_lines = []
        for entry in self.memory["entries"]:
            source_id = entry['source_id']
            content = entry['content']
            memory_lines.append(f"[{source_id}] {content}")
        memory_str = "\n".join(memory_lines)

        steps_val = obs["steps"]
        inv_val = obs["inventory"]

        prompt = f"""You are navigating an environment.
Current position: {pos}
Inventory: {inv_val}
Steps taken: {steps_val}
Feedback from last action: {feedback}
Visited cells count: {len(self.visited)}

Recent episode record (position and world response):
{record_str}

All memory entries (whole):
{memory_str}

Instructions:
1. Think in a few short lines about your current position, inventory, relevant memory entries (citing source_id or stating 'no entry applies'), target unvisited cell, and plan to sweep the map without wandering.
2. If the world refused a move, name the memory entry stating what is needed, or say no entry applies.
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