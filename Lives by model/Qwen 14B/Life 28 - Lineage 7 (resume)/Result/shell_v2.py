import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.short_term_memory = []

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        visible_tiles = self.get_visible_tiles(grid_rows, x, y)
        inventory = obs["inventory"]

        # Prepare the prompt
        prompt = f"Current position: ({x}, {y})\n"
        prompt += f"Inventory: {', '.join(inventory)}\n"
        prompt += "Visible tiles:\n"
        for row in visible_tiles:
            prompt += " ".join(row) + "\n"
        
        # Add memory entries to the prompt
        prompt += "Memory entries:\n"
        for entry in self.memory["entries"]:
            prompt += f"{entry['statement']} - {entry['evidence_quote']}\n"

        # Add short-term memory to the prompt
        prompt += "Short-term memory:\n"
        for step in self.short_term_memory[-5:]:  # Limit to last 5 steps
            prompt += step + "\n"

        # Instructions for the model
        prompt += "Answer with exactly one action word: up, down, left, right, wait.\n"

        # Call the model
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1

        # Extract the action word
        action_word = self.extract_action(response)
        if not action_word:
            action_word = "wait"

        # Update short-term memory
        self.short_term_memory.append(f"did {action_word} -> {response.strip()}")

        return action_word

    def get_visible_tiles(self, grid_rows, x, y):
        visible_tiles = []
        for i in range(max(0, y-1), min(len(grid_rows), y+2)):
            row = []
            for j in range(max(0, x-1), min(len(grid_rows[i]), x+2)):
                row.append(grid_rows[i][j])
            visible_tiles.append(row)
        return visible_tiles

    def extract_action(self, response):
        action_words = ["up", "down", "left", "right", "wait"]
        words = re.findall(r'\b\w+\b', response)
        for word in words:
            if word.lower() in action_words:
                return word.lower()
        return None

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
