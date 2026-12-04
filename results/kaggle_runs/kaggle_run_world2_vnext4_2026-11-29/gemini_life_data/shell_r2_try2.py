import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_log = []

    def act(self, obs):
        parsed = _parse_grid(obs)
        if isinstance(parsed, dict):
            current_pos = parsed.get("agent", (0, 0))
        else:
            current_pos = (0, 0)
            for r_idx, row in enumerate(obs.get("grid", "").splitlines()):
                for c_idx, char in enumerate(row):
                    if char == '@':
                        current_pos = (c_idx, r_idx)
                        break

        inventory = obs.get("inventory", [])
        feedback = obs.get("feedback", "None")

        if self.episode_log:
            self.episode_log[-1]["feedback"] = feedback

        self.episode_log.append({
            "pos": current_pos,
            "action": None,
            "feedback": "Pending"
        })

        record_lines = []
        for step_idx, entry in enumerate(self.episode_log[:-1], start=1):
            record_lines.append(f"  at {entry['pos']} did {entry['action']} -> {entry['feedback']}")
        record_str = "\n".join(record_lines) if record_lines else "  (No previous steps in this episode yet)"

        mem_entries = self.memory.get("entries", [])
        mem_lines = []
        for m in mem_entries:
            mem_lines.append(f"- ID: {m.get('source_id')} | Content: {m.get('content')}")
        mem_str = "\n".join(mem_lines) if mem_lines else "  (No memory entries)"

        grid_text = obs.get("grid", "")

        prompt = f"""You are an autonomous agent navigating a gridworld.
Current position: {current_pos}
Inventory: {inventory}
Steps taken so far in this episode: {len(self.episode_log) - 1}

CURRENT EPISODE RECORD:
{record_str}

ALL MEMORY ENTRIES (Rule 2 & 6: shown whole):
{mem_str}

CURRENT GRID MAP (@ is you):
{grid_text}

Instructions:
1. Think in a few short lines: state where you are, what you hold, which memory entry (source_id) you are acting on (or 'no entry applies'), and your plan.
2. If the world's previous answer surprised you, name which entry was wrong.
3. END your reply with exactly one action word on the final line, alone, from the set: up, down, left, right, wait.
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        action = "wait"
        if reply:
            lines = [line.strip() for line in reply.strip().splitlines() if line.strip()]
            if lines:
                candidate = lines[-1].lower()
                candidate = re.sub(r'[^a-z]', '', candidate)
                valid_actions = {"up", "down", "left", "right", "wait"}
                if candidate in valid_actions:
                    action = candidate
                else:
                    words = re.findall(r'\b(up|down|left|right|wait)\b', reply.lower())
                    if words:
                        action = words[-1]

        self.episode_log[-1]["action"] = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)