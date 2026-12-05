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
        visible_tiles = [grid_rows[i][j] for i in range(len(grid_rows)) for j in range(len(grid_rows[0])) if abs(i - x) + abs(j - y) <= 2]
        inventory = [item['item'] for item in obs['inventory']]
        
        prompt = f"Current position: ({x}, {y})\nVisible tiles: {visible_tiles}\nInventory: {inventory}\n\nMemory:\n{json.dumps([entry for entry in self.memory['entries'] if 'tags' in entry and 'short' in entry['tags']], indent=2)}\n\nWhat should I do next?"
        
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        action = response.strip().lower()
        while action not in ["up", "down", "left", "right", "wait"]:
            response = self.model_fn(f"Invalid action '{action}'. Please choose a valid action: up, down, left, right, wait.", max_new_tokens=8, temperature=0.1)
            self.model_calls += 1
            action = response.strip().lower()
        
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
