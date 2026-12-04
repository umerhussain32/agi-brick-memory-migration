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
        visible_tiles = [grid_rows[i][j] for i in range(len(grid_rows)) for j in range(len(grid_rows[0])) if abs(i - x) + abs(j - y) <= 2]
        inventory = [entry["statement"] for entry in self.memory["entries"] if entry["kind"] == "fact" and "picked up" in entry["statement"]]
        
        prompt = f"Current position: {x}, {y}\nVisible tiles: {visible_tiles}\nInventory: {inventory}\n\nRules:\n"
        for entry in self.memory["entries"]:
            if entry["kind"] == "rule":
                prompt += f"{entry['statement']}: {entry['evidence_quote']}\n"
        
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        move = response.strip().lower()
        if move not in ["up", "down", "left", "right", "wait"]:
            move = "wait"  # Default to wait if invalid move is returned
        
        return move

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
