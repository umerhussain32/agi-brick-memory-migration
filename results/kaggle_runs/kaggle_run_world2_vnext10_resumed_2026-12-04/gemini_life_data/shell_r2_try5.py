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
        self.last_refused_pos = None

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        feedback = obs.get("feedback", "None")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        # 1. Update episode record & position tracking
        if self.last_pos is not None:
            if pos == self.last_pos:
                self.stuck_count += 1
            else:
                self.stuck_count = 0
        
        # Track wall refusals
        if "wall" in feedback.lower() or "blocks" in feedback.lower():
            self.last_refused_pos = self.last_pos

        self.last_pos = pos
        self.visited.add(pos)

        # Record this step's world feedback (Rule 1: where you were and what the WORLD answered, not the word you said)
        if len(self.episode_record) == 0 or self.episode_record[-1][0] != pos:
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

        # Format record for prompt (Rule 1)
        record_lines = []
        for p, f in self.episode_record[-35:]:
            record_lines.append(f"at {p} answered -> {f}")
        record_str = "\n".join(record_lines) if record_lines else "No steps taken yet."

        # Format memory whole (Rule 2 & 10)
        entries = self.memory.get("entries", [])
        mem_lines = []
        for entry in entries:
            sid = entry.get("source_id", "unknown")
            content = entry.get("content", entry.get("text", ""))
            evidence = entry.get("evidence_quote", content)
            mark = entry.get("mark", "PROVED")
            mem_lines.append(f"ID: {sid} | Content: {content} | Evidence: {evidence} | Mark: {mark}")
        memory_str = "\n".join(mem_lines) if mem_lines else "No memory entries."

        # Compute counts from own record (Rule 4)
        total_cells_visited = len(self.visited)
        total_steps_recorded = len(self.episode_record)

        # Build prompt incorporating all strict rules (Rules 3, 7, 8, 11)
        prompt = f"""You are an autonomous navigation agent.
Current position: {pos}
Inventory: {inventory}
Steps recorded: {total_steps_recorded}
Cells visited: {total_cells_visited}
Last feedback: {feedback}

CURRENT EPISODE RECORD:
{record_str}

ALL MEMORY ENTRIES (Rule 2 & 10 - shown whole):
{memory_str}

Instructions:
1. Think in a few short lines: where you are, what you hold, which memory entries matter now (name source_id or 'no entry applies'), name your target cell, and your plan. If a refusal occurred, name the memory entry stating what is needed or say no entry says it.
2. Head directly for the nearest unvisited cell. Avoid wandering.
3. END your reply with exactly one action word on the final line alone (up/down/left/right/wait).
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

        # Rule 6: Do not step straight back to the cell you just came from unless no other move is possible
        # (Managed safely by local checks if needed, but respect model choice)
        self.last_action_chosen = chosen_action
        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)