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
        self.visited = set()
        self.last_pos = None
        self.stuck_count = 0
        self.last_action_direction = None

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        steps_taken = obs.get("steps", 0)
        inventory = obs.get("inventory", [])
        feedback = obs.get("feedback", "None")

        # Update position and visited set
        if self.last_pos == pos:
            self.stuck_count += 1
        else:
            self.stuck_count = 0
        
        # Record world answer to the previous step before updating position
        if self.history:
            self.history[-1]["world_answer"] = feedback

        self.last_pos = pos
        self.visited.add(pos)

        # Stuck-breaker rule: if stuck for 4 steps, override with an untried/different direction
        if self.stuck_count >= 4:
            dirs = ["up", "down", "left", "right"]
            if self.last_action_direction in dirs:
                dirs.remove(self.last_action_direction)
            forced_action = dirs[steps_taken % len(dirs)]
            self.stuck_count = 0
            self.history.append({
                "pos": pos,
                "action": forced_action,
                "world_answer": "Stuck-breaker forced override",
                "source_id": "stuck_breaker",
                "applied_entry": "stuck_breaker"
            })
            self.last_action_direction = forced_action
            return forced_action

        # Format full memory entries as required by Rule 2 and Rule 10 (showing whole entries)
        memory_entries_str = ""
        entries = self.memory.get("entries", [])
        for entry in entries:
            memory_entries_str += f"- ID: {entry.get('source_id')}\n  Content: {entry.get('content')}\n"

        # Format recent history for the prompt (Rule 1)
        history_str = ""
        for h in self.history[-15:]:
            history_str += f"at {h.get('pos')} did {h.get('action')} -> {h.get('world_answer')}\n"

        prompt = f"""You are an autonomous agent navigating a map to explore and reach the exit efficiently.
Current Position: {pos}
Inventory: {inventory}
Steps taken: {steps_taken}
Last feedback from world: {feedback}
Visited cells count: {len(self.visited)}

MEMORY ENTRIES (all given entries shown whole):
{memory_entries_str}

MY RECORD OF RECENT STEPS:
{history_str}

Instructions:
1. Think in a few short lines: state where you are, what you hold, which memory entry matters now (name its source_id or say 'no entry applies'), name your target unvisited cell, and outline your systematic sweeping plan to avoid wandering.
2. If the world's answer surprised you, state which entry was wrong.
3. End your reply with exactly one action word on the final line alone (up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line or last valid action word
        words = re.findall(r'\b(up|down|left|right|wait)\b', reply.lower())
        chosen_action = words[-1] if words else "wait"

        # Record this step
        self.history.append({
            "pos": pos,
            "action": chosen_action,
            "world_answer": "Pending",
            "source_id": "mind_choice"
        })
        self.last_action_direction = chosen_action

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)