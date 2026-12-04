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
        self.stuck_count = 0
        self.last_action_chosen = 'wait'

    def act(self, obs):
        grid_text, pos = _parse_grid(obs)
        feedback = obs.get("feedback", "None")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        # 1. Update episode record & position tracking
        if self.last_pos is not None:
            if pos == self.last_pos:
                self.stuck_count += 1
            else:
                self.stuck_count = 0
        self.last_pos = pos
        self.visited.add(pos)

        # Record this step's world feedback (Rule 1: record world's answers, not the word said)
        self.episode_record.append((pos, feedback))

        # 12. Stuck breaker check (4 steps in a row same pos)
        if self.stuck_count >= 4:
            self.stuck_count = 0
            dirs = ['up', 'down', 'left', 'right']
            for d in dirs:
                if d != self.last_action_chosen:
                    self.last_action_chosen = d
                    return d
            return 'up'

        # Format record for prompt (Rule 1 & Rule 4: all numbers counted from record)
        record_lines = []
        for i, (p, f) in enumerate(self.episode_record, 1):
            record_lines.append(f"Step {i}: at {p} answered -> {f}")
        record_str = "\n".join(record_lines) if record_lines else "No steps taken yet."

        # Format memory whole (Rule 2 & 10: show every memory entry, whole, with evidence)
        entries = self.memory.get("entries", [])
        mem_lines = []
        for entry in entries:
            sid = entry.get("source_id", "unknown")
            content = entry.get("content", entry.get("text", ""))
            evidence = entry.get("evidence_quote", content)
            mark = entry.get("mark", "PROVED")
            mem_lines.append(f"ID: {sid} | Content: {content} | Evidence: {evidence} | Mark: {mark}")
        memory_str = "\n".join(mem_lines) if mem_lines else "No memory entries."

        # Count total cells visited and steps from record (Rule 4)
        total_steps = len(self.episode_record)
        total_visited = len(self.visited)

        # Build prompt incorporating strict layout and rules (Rule 3, 7, 8, 11)
        prompt = f"""You are an autonomous agent navigating a grid.
Current position: {pos}
Inventory: {inventory}
Steps taken so far (counted from record): {total_steps}
Unique cells visited so far (counted from record): {total_visited}
Last feedback: {feedback}
Grid:
{grid_text}

COMPLETE EPISODE RECORD (Rule 1):
{record_str}

ALL MEMORY ENTRIES (Rule 2 & 10):
{memory_str}

Instructions:
1. Think in a few short lines: where you are, what you hold, which memory entries matter now, name your target cell, and your plan.
2. Name the memory entry source_id you are acting on (Rule 11) or say 'no entry applies'. If the world refused you, name the entry that says what it needs or state that no entry says it (Rule 8).
3. End your reply with exactly one action word on the final line alone (up/down/left/right/wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line's whole action word
        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        chosen_action = 'wait'

        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                chosen_action = tokens[-1]
                break

        self.last_action_chosen = chosen_action
        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)