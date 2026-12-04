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

        # If we have an active step in progress, update its world answer and position
        if len(self.episode_record) > 0 and player_pos:
            last_entry = self.episode_record[-1]
            if last_entry["world_answer"] is None:
                last_entry["world_answer"] = feedback
                last_entry["pos"] = player_pos

        current_pos = player_pos if player_pos else (0, 0)
        self.last_pos = current_pos

        # Create new record line placeholder for this current state before taking action
        record_line = {"pos": current_pos, "action": None, "world_answer": None}
        self.episode_record.append(record_line)

        # Format short-term record (Rule 1: one short line per step - where you were and what the WORLD answered)
        record_lines_str = ""
        for entry in self.episode_record[:-1]:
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

        prompt = f"""You are an intelligent agent exploring a grid world. Avoid dithering, walking in circles, or repeating moves that hit walls. Plan a deliberate path toward unvisited areas or goals.
Current Position: {current_pos}
Inventory: {inv_str}
Steps taken so far: {obs.get('steps', 0)}
Last World Feedback: {feedback}

CURRENT EPISODE RECORD (where you were and what the world answered):
{record_lines_str}

AVAILABLE MEMORY ENTRIES (must show all whole):
{mem_str}

GRID MAP:
{grid_text}

Instructions:
1. Think first in a few short lines: state your position, what you hold, which memory entry (source_id) matters now (or name 'no entry applies'), identify if any past entry was wrong if surprised, and state your plan to explore productively without looping.
2. End your reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line's whole action word (else the LAST whole action word)
        valid_actions = {"up", "down", "left", "right", "wait"}
        lines = [l.strip() for l in reply.splitlines() if l.strip()]
        
        chosen_action = "wait"
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                chosen_action = tokens[-1]
                break

        record_line["action"] = chosen_action
        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)