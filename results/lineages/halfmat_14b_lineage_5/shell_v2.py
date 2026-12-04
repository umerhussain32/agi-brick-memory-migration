import re
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_memory = []

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        inventory = obs.get("inventory", [])
        
        # Prepare memory entries for the prompt
        memory_entries = "\n".join([f"Statement: {entry['statement']}\nEvidence: {entry['evidence_quote']}" for entry in self.memory["entries"]])
        
        # Prepare episode memory for the prompt
        episode_memory_str = "\n".join(self.episode_memory)
        
        # Prepare the prompt
        prompt = (
            f"Current Position: ({x}, {y})\n"
            f"Inventory: {', '.join(inventory)}\n"
            f"Grid:\n{self._format_grid(grid_rows)}\n\n"
            f"Memory Entries:\n{memory_entries}\n\n"
            f"Episode Memory:\n{episode_memory_str}\n\n"
            "Instructions: Based on the above information, determine the next action to take. "
            "Answer with exactly one action word: up, down, left, right, or wait."
        )
        
        # Call the model
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        
        # Extract the action word
        action = self._extract_action(response)
        
        # Update episode memory
        self.episode_memory.append(f"Action: {action}")
        
        return action

    def _format_grid(self, grid_rows):
        return "\n".join([" ".join(row) for row in grid_rows])

    def _extract_action(self, response):
        action_words = ["up", "down", "left", "right", "wait"]
        words = re.findall(r'\b\w+\b', response)
        for word in words:
            if word in action_words:
                return word
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
