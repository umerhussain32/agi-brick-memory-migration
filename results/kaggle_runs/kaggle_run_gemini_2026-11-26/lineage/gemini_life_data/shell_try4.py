import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.history = []
        self.last_pos = None

    def act(self, obs):
        parsed = _parse_grid(obs)
        cur_pos = parsed["player"] if isinstance(parsed, dict) and "player" in parsed else parsed[0]
        
        feedback = obs.get("feedback", "None")
        if self.last_pos is not None and feedback != "None":
            self.history.append((self.last_pos, feedback))
            if len(self.history) > 15:
                self.history.pop(0)
        self.last_pos = cur_pos

        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        history_lines = []
        for pos, fb in self.history:
            history_lines.append(f"  at {pos} -> {fb}")
        history_str = "\n".join(history_lines) if history_lines else "  (No previous steps yet)"

        memory_entries = []
        if isinstance(self.memory, dict):
            entries = self.memory.get("entries", [])
            for entry in entries:
                sid = entry.get("source_id", "unknown")
                rule = entry.get("rule") or entry.get("text") or entry.get("content", "")
                trigger = entry.get("trigger", "general context")
                content = entry.get("content", rule)
                memory_entries.append(f"[{sid}] Trigger: {trigger} | Evidence/Content: {content}")
        memory_str = "\n".join(memory_entries) if memory_entries else "  (No memory entries available)"

        prompt = f"""You are an autonomous spatial agent exploring a grid world.
Current Position: {cur_pos}
Inventory: {inventory}
Steps Taken: {steps}
Last World Feedback: {feedback}

RECENT EPISODE RECORD (Position and World Response):
{history_str}

AVAILABLE MEMORY ENTRIES (Rule + Evidence):
{memory_str}

GRID MAP:
{grid_text}

Instructions:
1. Think carefully in 3-4 short lines: state your current location, what you hold, which memory entries apply, and your immediate plan.
2. End your entire response with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        valid_actions = {"up", "down", "left", "right", "wait"}
        lines = [line.strip() for line in reply.splitlines() if line.strip()]
        
        chosen_action = "wait"
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                chosen_action = tokens[-1]
                break

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)