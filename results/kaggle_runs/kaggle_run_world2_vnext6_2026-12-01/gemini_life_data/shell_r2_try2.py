import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.record = []
        self.visited = set()
        self.last_pos = None

    def act(self, obs):
        grid_text, pos = _parse_grid(obs)
        self.visited.add(pos)
        self.last_pos = pos

        feedback = obs["feedback"]
        steps = obs["steps"]
        inventory = obs["inventory"]

        record_lines = []
        for r in self.record:
            record_lines.append(f"at {r['pos']} did {r['action']} -> {r['feedback']}")
        record_str = "\n".join(record_lines) if record_lines else "No steps taken yet."

        memory_entries = self.memory["entries"]
        mem_lines = []
        for entry in memory_entries:
            sid = entry.get("source_id", "unknown")
            trigger = entry.get("trigger", entry.get("fact_text", ""))
            rule = entry.get("rule", "")
            evidence = entry.get("evidence_quote", "")
            if rule:
                mem_lines.append(f"[{sid}] trigger: {trigger} | rule: {rule} | evidence: {evidence}")
            else:
                mem_lines.append(f"[{sid}] fact: {trigger}")
        memory_str = "\n".join(mem_lines)

        visited_count = len(self.visited)
        total_steps = len(self.record)

        prompt = f"""You are an intelligent agent navigating a grid.
Current position: {pos}
Inventory: {inventory}
Steps taken in episode: {total_steps}
Visited cells count: {visited_count}
Last world feedback: {feedback}

LIVED RECORD OF THIS EPISODE:
{record_str}

MIGRATED MEMORY ENTRIES (ALL SHOWN WHOLE):
{memory_str}

Instructions:
1. Think in a few short lines about your current position, what you hold, which memory entry matters now (state its source_id or say 'no entry applies'), and your plan to explore unvisited cells and find keys/exits.
2. If the world's answer surprised you, name the memory entry that was wrong.
3. Choose your next move: up, down, left, right, or wait.
4. End your reply with exactly one action word on the final line, alone.

Think first, then give the action word."""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        action = "wait"
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                action = tokens[-1]
                break

        self.record.append({
            "pos": pos,
            "action": action,
            "feedback": feedback
        })

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)