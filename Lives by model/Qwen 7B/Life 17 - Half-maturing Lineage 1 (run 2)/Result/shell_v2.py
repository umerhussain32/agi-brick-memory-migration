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
        relevant_entries = self._get_relevant_entries(grid_rows, x, y)

        prompt = self._build_prompt(relevant_entries, grid_rows, x, y)
        response = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1

        action = self._parse_action(response)
        return action

    def _get_relevant_entries(self, grid_rows, x, y):
        relevant_entries = []
        for entry in self.memory["entries"]:
            if entry["kind"] == "map":
                continue
            if entry["kind"] == "rule":
                if "visible" not in entry or entry["visible"]:
                    relevant_entries.append(entry)
            elif entry["kind"] == "fact":
                if "visible" not in entry or entry["visible"]:
                    relevant_entries.append(entry)
            elif entry["kind"] == "death":
                if "visible" not in entry or entry["visible"]:
                    relevant_entries.append(entry)
        return relevant_entries

    def _build_prompt(self, relevant_entries, grid_rows, x, y):
        prompt = ""
        for entry in relevant_entries:
            prompt += f"{entry['statement']}\n"

        # Add visible tiles and inventory to the prompt
        for row_idx, row in enumerate(grid_rows):
            for col_idx, cell in enumerate(row):
                if (row_idx, col_idx) == (x, y):
                    prompt += f"At ({x}, {y}): {cell}\n"
                else:
                    prompt += f"({col_idx}, {row_idx}): {cell}\n"

        # Add inventory to the prompt
        prompt += "Inventory:\n"
        # Assuming inventory is stored somewhere in the memory
        inventory = self.memory.get("inventory", [])
        for item in inventory:
            prompt += f"- {item}\n"

        return prompt

    def _parse_action(self, response):
        actions = ["up", "down", "left", "right", "wait"]
        for action in actions:
            if action in response.lower():
                return action
        return "wait"

# Example usage:
# def model_fn(prompt, max_new_tokens, temperature):
#     return "move right"
#
# memory = {
#     "format_notes": "...",
#     "entries": [...]
# }
#
# agent = Agent(model_fn, memory)
# action = agent.act(observation)
