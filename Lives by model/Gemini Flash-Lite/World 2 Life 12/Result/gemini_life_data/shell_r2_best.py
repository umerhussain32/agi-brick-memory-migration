import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.history = []  # List of tuples: (pos, action, feedback)
        self.visited = set()
        self.stuck_count = 0
        self.last_pos = None

    def act(self, obs):
        grid_text, pos = _parse_grid(obs)
        feedback = obs.get("feedback", "")
        steps_taken = obs.get("steps", 0)

        # Record history if we have a previous state
        if self.history:
            # Update the last entry's feedback if needed or append new step
            pass

        # Track visited and position
        self.visited.add(pos)
        
        # Stuck-breaker logic (Rule 12)
        if self.last_pos == pos:
            self.stuck_count += 1
        else:
            self.stuck_count = 0
            self.last_pos = pos

        if self.stuck_count >= 4:
            self.stuck_count = 0
            # Force an untried direction or cycle through directions
            directions = ["up", "down", "left", "right"]
            # Pick one that doesn't immediately match the last action if possible
            last_action = self.history[-1][1] if self.history else "wait"
            alt_dirs = [d for d in directions if d != last_action]
            forced_action = alt_dirs[steps_taken % len(alt_dirs)]
            self.history.append((pos, forced_action, feedback))
            return forced_action

        # Format history for prompt (Rule 1)
        history_lines = []
        for p, a, f in self.history[-15:]:  # keep last 15 for context
            history_lines.append(f"  at {p} did {a} -> {f}")
        history_text = "\n".join(history_lines) if history_lines else "  (no previous steps yet)"

        # Format memory entries wholly (Rule 2 & 10)
        memory_entries = self.memory.get("entries", [])
        memory_text = ""
        for entry in memory_entries:
            sid = entry.get("source_id", "unknown")
            content = entry.get("content", "")
            memory_text.endswith(f"- [{sid}]: {content}\n")
            memory_text += f"- [{sid}]: {content}\n"

        prompt = f"""You are an autonomous agent navigating a map.
Current position: {pos}
Inventory: {obs.get("inventory", [])}
Steps taken: {steps_taken}
Last world feedback: {feedback}

MY HISTORY (Rule 1):
{history_text}

MEMORY ENTRIES (Rules 2 & 10):
{memory_text}

Instructions:
1. Think in a few short lines: where you are, what you hold, which memory entry (by source_id or 'no entry applies') matters now, and your target cell/plan.
2. END your reply with exactly one action word on the final line, alone (up/down/left/right/wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from reply (Rule 3)
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        action = "wait"
        valid_actions = {"up", "down", "left", "right", "wait"}
        
        # Scan from bottom up for a valid action word
        for line in reversed(lines):
            words = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if words:
                action = words[-1]
                break

        self.history.append((pos, action, feedback))
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)