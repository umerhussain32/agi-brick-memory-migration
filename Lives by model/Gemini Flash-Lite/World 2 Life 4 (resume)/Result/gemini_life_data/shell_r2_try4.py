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
        parsed = _parse_grid(obs)
        # parsed typically returns (grid_matrix, player_pos, entities) or similar
        # Let's inspect player position from parsed if available, or parse grid text.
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
        if self.last_pos and feedback:
            # We record what happened at last_pos for the previous action
            pass
        
        # If we have a record of steps, add the latest outcome
        if len(self.episode_record) > 0 and player_pos:
            # Update last record entry with the world feedback
            last_entry = self.episode_record[-1]
            last_entry["world_answer"] = feedback
            last_entry["pos"] = player_pos

        current_pos = player_pos if player_pos else (0, 0)
        self.last_pos = current_pos

        # Prepare new record line placeholder
        record_line = {"pos": current_pos, "action": None, "world_answer": None}
        self.episode_record.append(record_line)

        # Format short-term record (Rule 1: one short line per step - where you were and what the WORLD answered)
        record_lines_str = ""
        for step_idx, entry in enumerate(self.episode_record[:-1]):
            p = entry.get("pos", (0,0))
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

        prompt = f"""You are an intelligent agent exploring a grid world.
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
1. Think first in a few short lines: state your position, what you hold, which memory entry (source_id) matters now (or say 'no entry applies'), identify if any past entry was wrong if surprised, and state your plan.
2. End your reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line's whole action word (else the LAST whole action word)
        valid_actions = {"up", "down", "left", "right", "wait"}
        lines = [l.strip() for l in reply.splitlines() if l.strip()]
        
        chosen_action = "wait"
        # Search from bottom up for a valid action word
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                chosen_action = tokens[-1]
                break

        record_line["action"] = chosen_action
        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)