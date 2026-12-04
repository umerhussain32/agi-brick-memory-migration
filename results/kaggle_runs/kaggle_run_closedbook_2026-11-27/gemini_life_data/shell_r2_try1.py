import re
import json
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.history = []
        self.last_pos = None

    def act(self, obs):
        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "")

        # Find current position using _parse_grid
        parsed = _parse_grid(obs)
        curr_pos = None
        for r_idx, row in enumerate(parsed):
            for c_idx, cell in enumerate(row):
                if cell == "@":
                    curr_pos = (c_idx + 1, r_idx + 1)
                    break
            if curr_pos:
                break

        if self.last_pos and feedback:
            # We record where we were and what the world answered
            self.history.append((self.last_pos, feedback))

        self.last_pos = curr_pos

        # Build short-term record of this episode
        record_lines = []
        for pos, fb in self.history:
            record_lines.append(f"  at {pos} -> {fb}")
        record_str = "\n".join(record_lines) if record_lines else "  (No steps taken yet in this episode)"

        # Format memory entries completely (rule + evidence)
        mem_entries = self.memory.get("entries", [])
        mem_lines = []
        for entry in mem_entries:
            if "details" in entry:
                d = entry["details"]
                rule = d.get("rule", "")
                evidence = d.get("evidence_quote", d.get("proof", ""))
                mem_lines.append(f"- Rule: {rule} | Evidence: {evidence}")
            elif "content" in entry:
                mem_lines.append(f"- Fact: {entry['content']}")
        memory_str = "\n".join(mem_lines) if mem_lines else "  (No memory entries)"

        prompt = f"""You are navigating a gridworld.
Current grid:
{grid_text}

Inventory: {inventory}
Steps taken in episode (counted from record): {len(self.history)}
Last feedback: {feedback}

YOUR EPISODE RECORD:
{record_str}

RELEVANT MEMORY ENTRIES:
{memory_str}

Instructions:
1. Think in a few short lines about your current position, inventory, relevant memory entries, and your plan.
2. END the reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line's whole action word (or last whole action word)
        valid_actions = {"up", "down", "left", "right", "wait"}
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        
        chosen_action = "wait"
        for line in reversed(lines):
            words = re.findall(r'\b[a-zA-Z]+\b', line.lower())
            found = None
            for w in reversed(words):
                if w in valid_actions:
                    found = w
                    break
            if found:
                chosen_action = found
                break

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)