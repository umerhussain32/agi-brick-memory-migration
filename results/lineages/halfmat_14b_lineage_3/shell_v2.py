import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        visible_tiles = self.get_visible_tiles(grid_rows, x, y)
        inventory = obs["inventory"]
        
        # Prepare the prompt
        prompt = f"Current position: ({x}, {y})\n"
        prompt += f"Visible tiles:\n{self.format_grid(visible_tiles)}\n"
        prompt += f"Inventory: {inventory}\n\n"
        prompt += "Memory entries:\n"
        for entry in self.memory["entries"]:
            prompt += f"{entry['statement']}\n"
        
        # Call the model
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        # Parse the action from the response
        action = self.parse_action(response)
        return action

    def get_visible_tiles(self, grid_rows, x, y):
        visible_tiles = []
        for i in range(max(0, y-1), min(len(grid_rows), y+2)):
            row = grid_rows[i]
            for j in range(max(0, x-1), min(len(row), x+2)):
                visible_tiles.append((i, j, row[j]))
        return visible_tiles

    def format_grid(self, tiles):
        formatted_grid = ""
        for i, j, tile in tiles:
            formatted_grid += f"({i}, {j}): {tile}\n"
        return formatted_grid

    def parse_action(self, response):
        action_words = ["up", "down", "left", "right", "wait"]
        attempts = 0
        while attempts < 3:
            match = re.search(r"\b(up|down|left|right|wait)\b", response, re.IGNORECASE)
            if match:
                return match.group(1).lower()
            attempts += 1
            response += "\nPlease provide a valid action."
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
