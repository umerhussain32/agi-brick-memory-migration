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
        self.last_pos = None

    def act(self, obs):
        grid_text = obs.get("grid", "")
        player_pos = None
        lines = grid_text.splitlines()
        for r_idx, line in enumerate(lines):
            for c_idx, ch in enumerate(line):
                if ch == "@":
                    player_pos = (c_idx + 1, r_idx + 1)
                    break
            if player_pos:
                break

        feedback = obs.get("feedback", "None")
        
        # If we have an active record line waiting for this turn's feedback, update it
        if len(self.episode_record) > 0:
            self.episode_record[-1]["world_answer"] = feedback
            if player_pos:
                self.episode_record[-1]["pos"] = player_pos

        current_pos = player_pos if player_pos else (0, 0)
        self.last_pos = current_pos

        # Create a new record placeholder for this step
        record_line = {"pos": current_pos, "action": None, "world_answer": None}
        self.episode_record.append(record_line)

        # Format short-term record (Rule 1: one short line per step - where you were and what the WORLD answered)
        record_lines_str = ""
        for step_idx, entry in enumerate(self.episode_record[:-1]):
            p = entry.get("pos", (0, 0))
            a = entry.get("action", "wait")
            w = entry.get("world_answer", "")
            record_lines_str += f"  at {p} did {a} -> {w}\n"
        if not record_lines_str:
            record_lines_str = "  (No previous steps yet in this episode)\n"

        # Format all memory entries whole (Rule 2, Rule 6)
        mem_entries = self.memory.get("entries", [])
        mem_str = ""
        for entry in mem_entries:
            sid = entry.get("source_id", "unknown")
            content = entry.get("content", "")
            mem_str += f"- [{sid}] {content}\n"

        inventory = obs.get("inventory", [])
        inv_str = ", ".join(inventory) if inventory else "nothing"

        prompt = f"""You are an intelligent agent exploring a grid world. You must navigate purposefully, avoid random waiting or backtracking, collect useful items, open doors, and reach the exit efficiently.
Current Position: {current_pos}
Inventory: {inv_str}
Steps taken so far: {obs.get('steps', 0)}
Last World Feedback: {feedback}

CURRENT EPISODE RECORD (where you were and what the world answered):
{record_lines_str}

AVAILABLE MEMORY ENTRIES (must show all whole):
{mem_str}

GRID MAP (@ is you):
{grid_text}

Instructions:
1. Think first in 3-4 short lines:
   - State your current position and inventory.
   - Name the memory entry source_id you are acting on (or say 'no entry applies').
   - If surprised by the world's answer, name which entry was wrong.
   - Outline your specific movement plan to explore new cells or reach objectives without looping.
2. End your reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line's whole action word (else the LAST whole action word)
        chosen_action = "wait"
        lines = [l.strip() for l in reply.splitlines() if l.strip()]
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                chosen_action = tokens[-1]
                break

        record_line["action"] = chosen_action
        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)