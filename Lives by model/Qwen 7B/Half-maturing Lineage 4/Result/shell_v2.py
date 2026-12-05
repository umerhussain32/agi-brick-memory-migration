import re
import json
from collections import defaultdict
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        visible_tiles = [grid_rows[i][j] for i in range(max(0, x-1), min(len(grid_rows), x+2)) for j in range(max(0, y-1), min(len(grid_rows[0]), y+2))]
        inventory = obs["inventory"]

        prompt = f"Current position: {x}, {y}\nVisible tiles: {visible_tiles}\nInventory: {inventory}\n\nMemory:\n{json.dumps(self.memory, indent=2)}\n"

        for entry in self.memory["entries"]:
            if entry["kind"] == "rule":
                prompt += f"{entry['statement']}\n"

        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1

        action = None
        for word in response.split():
            if word in ["up", "down", "left", "right", "wait"]:
                action = word
                break

        if action is None:
            action = "wait"

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
