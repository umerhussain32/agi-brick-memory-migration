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

    def act(self, obs):
        # 1. Parse current position from grid using _parse_grid
        grid_info = _parse_grid(obs)
        pos = grid_info.get("agent_pos", (0, 0))

        # 2. Extract feedback from previous step if any, and record it
        feedback = obs.get("feedback", "None")
        if self. episode_record:
            # Update the last entry with the actual feedback received
            last_entry = self.episode_record[-1]
            last_entry["feedback"] = feedback
        
        # Add new record line for current position
        self.episode_record.append({
            "pos": pos,
            "feedback": "Pending"
        })

        # 3. Build history string for prompt showing whole memory entries (statement + evidence)
        memory_lines = []
        if isinstance(self.memory, dict) and "entries" in self.memory:
            for entry in self.memory["entries"]:
                source_id = entry.get("source_id", "")
                cat = entry.get("category", "")
                cond = entry.get("condition", "")
                mech = entry.get("mechanic", entry.get("content", ""))
                ev = entry.get("verbatim_evidence", "")
                if ev:
                    memory_lines.append(f"[{source_id}] ({cat}) {cond} -> {mech} | Evidence: {ev}")
                else:
                    memory_lines.append(f"[{source_id}] ({cat}) -> {mech}")
        memory_str = "\n".join(memory_lines) if memory_lines else "No memory entries."

        # 4. Build episode record string
        record_lines = []
        for i, step in enumerate(self.episode_record[:-1]):
            record_lines.append(f"  at {step['pos']} -> {step['feedback']}")
        record_str = "\n".join(record_lines) if record_lines else "  (No previous steps yet)"

        # 5. Count numbers from own record
        total_steps = len(self.episode_record) - 1
        
        # 6. Construct prompt fulfilling all rules
        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        
        prompt = f"""You are an autonomous agent navigating a grid.
Current Position: {pos}
Inventory: {inventory}
Total Steps Taken (counted from record): {total_steps}

Grid:
{grid_text}

Episode Record:
{record_str}

Memory Entries (Rule & Evidence):
{memory_str}

Instructions:
Think first in a few short lines:
- Where you are
- What you hold
- Which memory entries matter now
- Your plan

End your reply with exactly one action word (up, down, left, right, wait) on the final line, alone.
"""

        # 7. Call model_fn
        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # 8. Extract action from the final line's whole action word (or last whole action word)
        valid_actions = {"up", "down", "left", "right", "wait"}
        chosen_action = "wait"
        
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        for line in reversed(lines):
            words = re.findall(r'\b[a-zA-Z]+\b', line.lower())
            for word in reversed(words):
                if word in valid_actions:
                    chosen_action = word
                    break
            if chosen_action in valid_actions and chosen_action != "wait":
                break
            # If we found a valid action anywhere in the line, check if it's the last one
            found_in_line = [w for w in words if w in valid_actions]
            if found_in_line:
                chosen_action = found_in_line[-1]
                break

        # Record what action was chosen for the current step log
        if self.episode_record:
            self.episode_record[-1]["action"] = chosen_action

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)