import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.short_term_memory = []
        self.model_calls = 0

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        inventory = obs["inventory"]
        
        # Retrieve relevant memory entries
        relevant_entries = self.memory["entries"]
        
        # Prepare the prompt
        prompt = f"Current position: ({x}, {y})\nInventory: {inventory}\nGrid:\n"
        for row in grid_rows:
            prompt += "".join(row) + "\n"
        
        prompt += "Memory entries:\n"
        for entry in relevant_entries:
            prompt += f"{entry['statement']}\n{entry['evidence_quote']}\n"
        
        prompt += "Short-term memory:\n"
        for step in self.short_term_memory:
            prompt += step + "\n"
        
        prompt += "Action to take (one of 'up', 'down', 'left', 'right', 'wait'):\n"
        
        # Call the model function
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        # Extract the action word
        action_words = ["up", "down", "left", "right", "wait"]
        words = re.findall(r'\b\w+\b', response)
        for word in words:
            if word in action_words:
                return word
        
        # If no valid action word is found, return "wait"
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
