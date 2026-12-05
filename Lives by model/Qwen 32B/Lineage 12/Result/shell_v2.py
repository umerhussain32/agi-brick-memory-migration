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
        grid_rows, (x, y) = _parse_grid(obs["grid"])
        inventory = obs["inventory"]
        feedback = obs["feedback"]
        level = grid_rows[0].strip()[1]  # Extract level from the grid

        # Update episode record
        if feedback:
            self.episode_record.append(f"did {obs['action']} -> {feedback}")
        else:
            self.episode_record.append(f"did {obs['action']} -> You move.")

        # Retrieve relevant memory entries
        relevant_memory = []
        for entry in self.memory["entries"]:
            if level in entry["evidence_quote"]:
                relevant_memory.append(f"Memory: {entry['statement']} - {entry['evidence_quote']}")

        # Build the prompt
        prompt = (
            "You are playing a grid-world game. Symbols: @ you, # wall, . floor,\n"
            "S start, E exit, r/b/g keys, R/B/G locked doors, o shield orb, * gem,\n"
            "~ ember floor, p portal. Some rules of this world are hidden; your memory\n"
            "notes and the feedback messages tell you what you have learned.\n"
            "Goal: reach the exit E. Stepping on an item picks it up.\n\n"
        )
        prompt += "Memory notes:\n"
        if relevant_memory:
            prompt += "\n".join(relevant_memory) + "\n\n"
        else:
            prompt += "(no memory notes)\n\n"

        prompt += (
            f"Grid:\n"
            f"{''.join(grid_rows)}\n\n"
            f"You are at row {y + 1}, column {x + 1}. Inventory: {inventory}\n"
            f"Last feedback: {feedback}\n"
            f"Your recent moves (action -> result):\n"
        )
        prompt += "\n".join(self.episode_record) + "\n\n"

        prompt += (
            "LONG-TERM MEMORY (from your memory module — this persists across attempts):\n"
            "Map memory: you have visited 0 distinct cells of this level across all attempts.\n"
            "Hard facts your module recorded (the world's own words — trust these):\n"
        )
        for entry in self.memory["entries"]:
            prompt += f"- [{level} attempt {obs['step']}] {entry['evidence_quote']}\n"
        prompt += "\n"

        prompt += (
            "Rules for moving:\n"
            "- If feedback says a wall blocks you, that direction is a wall from that cell. Never repeat a blocked move.\n"
            "- Prefer directions listed as not visited yet. Explore new cells instead of pacing back and forth between two cells.\n"
            "Think about your current situation, what you have learned, and what you should do next.\n"
            "End your reply with exactly one action word: up, down, left, right, or wait.\n"
        )

        # Call the model
        for _ in range(3):
            response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
            self.model_calls += 1
            action = self._parse_action(response)
            if action:
                return action

        return "wait"

    def _parse_action(self, response):
        # Extract the last whole action word from the response
        words = re.findall(r'\b(up|down|left|right|wait)\b', response.lower())
        if words:
            return words[-1]
        return None

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
