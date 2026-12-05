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
        inventory = obs.get("inventory", [])
        
        # Retrieve relevant memory entries
        memory_entries = self.memory.get("entries", [])
        memory_str = "\n".join([f"{entry['statement']} (Evidence: {entry['evidence_quote']})" for entry in memory_entries])
        
        # Construct the prompt
        prompt = (
            f"Current Position: ({x}, {y})\n"
            f"Inventory: {', '.join(inventory)}\n"
            f"Grid:\n{self._format_grid(grid_rows)}\n\n"
            f"Memory:\n{memory_str}\n\n"
            "What should I do next? (up, down, left, right, wait)"
        )
        
        # Call the model and get the response
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        # Extract the action from the response
        action = self._extract_action(response)
        
        return action

    def _format_grid(self, grid_rows):
        return "\n".join([" ".join(row) for row in grid_rows])

    def _extract_action(self, response):
        actions = ["up", "down", "left", "right", "wait"]
        attempts = 0
        
        while attempts < 3:
            match = re.search(r"\b(up|down|left|right|wait)\b", response, re.IGNORECASE)
            if match:
                return match.group(1).lower()
            attempts += 1
            response += " Please specify a valid action."
        
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
