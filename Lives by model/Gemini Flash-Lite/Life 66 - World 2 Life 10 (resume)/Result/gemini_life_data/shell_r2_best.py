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
        grid, pos = _parse_grid(obs)
        feedback = obs["feedback"] if "feedback" in obs else "None"
        inventory = obs["inventory"] if "inventory" in obs else []
        steps = obs["steps"] if "steps" in obs else 0

        # 1. Update episode record & position tracking
        if self.last_pos is not None:
            if pos == self.last_pos:
                self.stuck_count += 1
            else:
                self.stuck_count = 0
        self.last_pos = pos
        self.visited.add(pos)

        # Record this step's world feedback (Rule 1: record where you were and what the WORLD answered)
        self.episode_record.append((pos, feedback))

        # 12. Stuck-breaker (4 steps same pos)
        if self.stuck_count >= 4:
            self.stuck_count = 0
            dirs = ['up', 'down', 'left', 'right']
            for d in dirs:
                if d != self.last_action_chosen:
                    self.last_action_chosen = d
                    return d
            return 'up'

        # Format record for prompt (Rule 1: show the record)
        record_lines = []
        for p, f in self.episode_record[-35:]:
            record_lines.append(f"at {p} answered -> {f}")
        record_str = "\n".join(record_lines) if record_lines else "No steps taken yet."

        # Format memory whole (Rule 2 & 10: show EVERY memory entry whole, statement AND evidence)
        entries = self.memory.get("entries", [])
        mem_lines = []
        for entry in entries:
            sid = entry.get("source_id", "unknown")
            content = entry.get("content", entry.get("text", ""))
            evidence = entry.get("evidence_quote", content)
            mark = entry.get("mark", "PROVED")
            mem_lines.append(f"ID: {sid} | Mark: {mark} | Content: {content} | Evidence: {evidence}")
        memory_str = "\n".join(mem_lines) if mem_lines else "No memory entries."

        # Compute counts from own record (Rule 4)
        cells_visited_count = len(self.visited)
        total_steps_recorded = len(self.episode_record)

        # Build prompt
        prompt = f"""You are an autonomous agent navigating a grid.
Current position: {pos}
Inventory: {inventory}
Steps counted from record: {total_steps_recorded}
Cells visited counted from record: {cells_visited_count}
Last world feedback: {feedback}

GRID MAP (@ is you):
{grid}

SHORT-TERM EPISODE RECORD (Rule 1):
{record_str}

ALL MEMORY ENTRIES (Rule 2 & 10 - shown whole):
{memory_str}

Instructions (Rule 3, 7, 8, 11):
1. Think in a few short lines: where you are, what you hold, which memory entries matter now (name source_id or 'no entry applies'), name your target cell, and your plan.
2. If any refusal occurred, name the memory entry that says what is needed or state plainly that no entry says it.
3. End your reply with exactly one action word on the final line alone (up/down/left/right/wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line's whole action word (Rule 3)
        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        chosen_action = 'wait'
        valid_actions = {'up', 'down', 'left', 'right', 'wait'}

        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                chosen_action = tokens[-1]
                break

        self.last_action_chosen = chosen_action
        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)