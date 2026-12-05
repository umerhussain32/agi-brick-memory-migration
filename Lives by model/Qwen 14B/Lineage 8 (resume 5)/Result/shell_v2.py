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
        inventory = obs.get("inventory", [])
        last_feedback = obs.get("last_feedback", "You are at the start. Find the exit (E).")
        
        # Update episode history
        self.episode_history.append(f"did {last_feedback}")

        # Prepare memory entries
        memory_entries = self.memory.get("entries", [])

        # Prepare the prompt
        prompt = (
            "You are playing a grid-world game. Symbols: @ you, # wall, . floor,\n"
            "S start, E exit, r/b/g keys, R/B/G locked doors, o shield orb, * gem,\n"
            "~ ember floor, p portal. Some rules of this world are hidden; your memory\n"
            "notes and the feedback messages tell you what you have learned.\n"
            "Goal: reach the exit E. Stepping on an item picks it up.\n\n"
        )

        # Add memory entries to the prompt
        for entry in memory_entries:
            prompt += f"Memory note: {entry['statement']}\n"

        prompt += f"\nGrid:\n"
        for row in grid_rows:
            prompt += "".join(row) + "\n"

        prompt += (
            f"\nYou are at row {y + 1}, column {x + 1}. Inventory: {inventory}\n"
            f"Last feedback: {last_feedback}\n"
            f"Around you:\n"
        )

        # Determine open directions
        open_directions = []
        if y > 0 and grid_rows[y - 1][x] != '#':
            open_directions.append("up")
        if y < len(grid_rows) - 1 and grid_rows[y + 1][x] != '#':
            open_directions.append("down")
        if x > 0 and grid_rows[y][x - 1] != '#':
            open_directions.append("left")
        if x < len(grid_rows[y]) - 1 and grid_rows[y][x + 1] != '#':
            open_directions.append("right")

        prompt += (
            f"- up: {'open floor' if 'up' in open_directions else 'wall'}\n"
            f"- down: {'open floor' if 'down' in open_directions else 'wall'}\n"
            f"- left: {'open floor' if 'left' in open_directions else 'wall'}\n"
            f"- right: {'open floor' if 'right' in open_directions else 'wall'}\n"
            f"Open directions you have NOT visited yet: {', '.join(open_directions)}\n"
            f"Distinct cells visited so far: {len(set([(r, c) for r, row in enumerate(grid_rows) for c, cell in enumerate(row) if cell in '@S.ErbRgo*~p']))}\n"
            f"Your recent moves (action -> result): {self.episode_history[-5:] if self.episode_history else '(start)'}\n\n"
        )

        prompt += (
            "LONG-TERM MEMORY (from your memory module — this persists across attempts):\n"
            "Map memory: you have visited 0 distinct cells of this level across all attempts.\n\n"
            "Rules for moving:\n"
            "- If feedback says a wall blocks you, that direction is a wall from that cell. Never repeat a blocked move.\n"
            "- Prefer directions listed as not visited yet. Explore new cells instead of pacing back and forth between two cells.\n"
            "Reply with exactly ONE action word: up, down, left, or right.\n"
        )

        # Generate response from model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the action word
        action_word = None
        for match in re.finditer(r'\b(up|down|left|right|wait)\b', response):
            action_word = match.group(0)
            break

        if not action_word:
            action_word = "wait"

        return action_word

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
