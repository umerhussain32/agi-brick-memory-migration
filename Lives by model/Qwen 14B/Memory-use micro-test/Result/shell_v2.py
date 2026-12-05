import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_record = []

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        inventory = obs["inventory"]
        last_feedback = obs.get("last_feedback", "")
        open_directions = obs.get("open_directions", {})
        distinct_cells_visited = obs.get("distinct_cells_visited", 0)
        recent_moves = obs.get("recent_moves", [])

        # Prepare the prompt
        prompt = (
            f"You are playing a grid-world game. Symbols: @ you, # wall, . floor,\n"
            f"S start, E exit, r/b/g keys, R/B/G locked doors, o shield orb, * gem,\n"
            f"~ ember floor, p portal. Some rules of this world are hidden; your memory\n"
            f"notes and the feedback messages tell you what you have learned.\n"
            f"Goal: reach the exit E. Stepping on an item picks it up.\n\n"
        )

        # Include memory entries
        if self.memory["entries"]:
            prompt += "Memory notes:\n"
            for entry in self.memory["entries"]:
                prompt += f"- {entry['statement']} (evidence: {entry['evidence_quote']})\n"
        else:
            prompt += "Memory notes:\n(no memory notes)\n"

        # Include grid
        prompt += "\nGrid:\n"
        for row in grid_rows:
            prompt += "".join(row) + "\n"

        # Include current state
        prompt += f"\nYou are at row {x}, column {y}. Inventory: {inventory}\n"
        prompt += f"Last feedback: {last_feedback}\n"
        prompt += f"Around you:\n"
        for direction, status in open_directions.items():
            prompt += f"- {direction}: {status}\n"
        prompt += f"Open directions you have NOT visited yet: {', '.join(open_directions.keys())}\n"
        prompt += f"Distinct cells visited so far: {distinct_cells_visited}\n"
        prompt += "Your recent moves (action -> result):\n"
        for move in recent_moves:
            prompt += f"{move}\n"

        # Include long-term memory
        prompt += "\nLONG-TERM MEMORY (from your memory module — this persists across attempts):\n"
        prompt += f"Map memory: you have visited 0 distinct cells of this level across all attempts.\n"
        prompt += "Hard facts your module recorded (the world's own words — trust these):\n"
        for entry in self.memory["entries"]:
            prompt += f"- {entry['statement']}\n"

        # Include rules for moving
        prompt += "\nRules for moving:\n"
        prompt += "- If feedback says a wall blocks you, that direction is a wall from that cell. Never repeat a blocked move.\n"
        prompt += "- Prefer directions listed as not visited yet. Explore new cells instead of pacing back and forth between two cells.\n"

        # Ask for thinking and action
        prompt += "\nThink about your current situation. Where are you? What do you have? Which memory entries matter now? What do you plan to do?\n"
        prompt += "Reply with exactly ONE action word: up, down, left, or right.\n"

        # Call the model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the action from the response
        action_words = re.findall(r'\b(up|down|left|right|wait)\b', response)
        if action_words:
            action = action_words[-1]
        else:
            action = "wait"

        # Record the action and response
        self.episode_record.append(f"did {action} -> {last_feedback}")

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
