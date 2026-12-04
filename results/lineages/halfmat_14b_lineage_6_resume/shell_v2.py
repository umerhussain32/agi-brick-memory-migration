import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_history = []

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        inventory = obs["inventory"]
        
        # Prepare the prompt
        prompt = self._prepare_prompt(grid_rows, x, y, inventory)
        
        # Call the model
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        # Extract the action from the response
        action = self._extract_action(response)
        
        # Update the episode history
        self.episode_history.append((obs, action))
        
        return action

    def _prepare_prompt(self, grid_rows, x, y, inventory):
        # Include the grid state
        grid_str = "\n".join(" ".join(row) for row in grid_rows)
        
        # Include the player's position
        position_str = f"Player position: ({x}, {y})"
        
        # Include the inventory
        inventory_str = f"Inventory: {', '.join(inventory)}"
        
        # Include the episode history
        history_str = "\n".join(f"Step {i+1}: {obs} -> {action}" for i, (obs, action) in enumerate(self.episode_history))
        
        # Include memory entries
        memory_entries = "\n".join(entry["statement"] for entry in self.memory["entries"])
        
        # Construct the full prompt
        prompt = (
            f"Grid:\n{grid_str}\n\n"
            f"{position_str}\n"
            f"{inventory_str}\n\n"
            f"Episode History:\n{history_str}\n\n"
            f"Memory Entries:\n{memory_entries}\n\n"
            "You are an AI agent navigating through a grid-based game. "
            "Your goal is to reach the exit. Use the following actions: "
            "up, down, left, right, wait. "
            "Answer with exactly one action word."
        )
        
        return prompt

    def _extract_action(self, response):
        # Define the possible actions
        actions = {"up", "down", "left", "right", "wait"}
        
        # Try to extract the action from the response
        words = re.findall(r'\b\w+\b', response)
        for word in words:
            if word in actions:
                return word
        
        # If no valid action is found, return "wait"
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
