import re
import json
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
        prompt = f"Current position: ({x}, {y})\nInventory: {inventory}\nGrid:\n"
        for row in grid_rows:
            prompt += "".join(row) + "\n"
        
        # Add memory entries to the prompt
        prompt += "\nMemory Entries:\n"
        for entry in self.memory["entries"]:
            prompt += f"{entry['statement']}\n"
        
        # Add episode history to the prompt
        prompt += "\nEpisode History:\n"
        for step in self.episode_history:
            prompt += f"{step}\n"
        
        # Instruct the model to respond with exactly one action word
        prompt += "\nPlease respond with one of the following actions: up, down, left, right, wait\n"
        
        # Call the model
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        # Extract the action word from the response
        action_words = ["up", "down", "left", "right", "wait"]
        for _ in range(3):
            match = re.search(r"\b(" + "|".join(action_words) + r")\b", response)
            if match:
                action = match.group(1)
                self.episode_history.append(f"did {action} -> {response.strip()}")
                return action
            response = self.model_fn(prompt + "\nPlease respond with one of the following actions: up, down, left, right, wait\n", max_new_tokens=8, temperature=0.1)
            self.model_calls += 1
        
        # If no valid action is found, return "wait"
        self.episode_history.append("did wait -> No valid action found")
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
