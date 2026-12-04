import re
import json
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
        prompt += f"Inventory: {inventory}\n"
        prompt += f"Visible tiles:\n{self.format_grid(visible_tiles)}\n"
        prompt += "Memory entries:\n"
        for entry in self.memory["entries"]:
            prompt += f"{entry['statement']}\n"

        # Generate action
        action = self.get_action_from_model(prompt)
        return action

    def get_visible_tiles(self, grid_rows, x, y):
        visible_tiles = []
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                nx, ny = x + dx, y + dy
                if 0 <= nx < len(grid_rows[0]) and 0 <= ny < len(grid_rows):
                    visible_tiles.append((nx, ny, grid_rows[ny][nx]))
        return visible_tiles

    def format_grid(self, tiles):
        formatted_grid = ""
        for _, _, tile in tiles:
            formatted_grid += f"{tile} "
        return formatted_grid.strip()

    def get_action_from_model(self, prompt):
        self.model_calls += 1
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        action = self.parse_action(response)
        return action

    def parse_action(self, response):
        action_words = ["up", "down", "left", "right", "wait"]
        for _ in range(3):
            match = re.search(r"\b(" + "|".join(action_words) + r")\b", response, re.IGNORECASE)
            if match:
                return match.group(1).lower()
            response += " Please give a clear direction."
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
