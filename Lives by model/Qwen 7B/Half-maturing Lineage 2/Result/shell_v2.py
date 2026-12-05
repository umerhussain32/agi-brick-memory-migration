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
        visible_tiles = [grid_rows[i][j] for i in range(len(grid_rows)) for j in range(len(grid_rows[0])) if abs(i - x) + abs(j - y) <= 1]
        inventory = obs['inventory']
        
        prompt = f"Current grid:\n{obs['grid']}\nVisible tiles: {visible_tiles}\nInventory: {inventory}\n\nRules and facts:\n"
        for entry in self.memory["entries"]:
            if entry["kind"] == "rule" or entry["kind"] == "fact":
                prompt += f"{entry['statement']} ({entry['evidence_quote']})\n"
        
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        actions = ["up", "down", "left", "right", "wait"]
        for action in actions:
            if action in response.lower():
                return action
        
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
