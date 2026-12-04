import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.episode_record = []
        self.model_calls = 0

    def act(self, obs):
        self.model_calls += 1
        grid_rows, (x, y) = _parse_grid(obs["grid"])
        inventory = obs["inventory"]
        feedback = obs["feedback"]

        # Update the episode record
        if feedback and feedback != "You are at the start. Find the exit (E).":
            self.episode_record.append(f"did {self.last_action} -> {feedback}")

        # Prepare the prompt
        prompt = (
            "You are playing a grid-world game. Symbols: @ you, # wall, . floor,\n"
            "S start, E exit, r/b/g keys, R/B/G locked doors, o shield orb, * gem,\n"
            "~ ember floor, p portal. Some rules of this world are hidden; your memory\n"
            "notes and the feedback messages tell you what you have learned.\n"
            "Goal: reach the exit E. Stepping on an item picks it up.\n\n"
            f"Memory notes:\n{self._format_memory_entries()}\n\n"
            "Grid:\n"
        )

        for row in grid_rows:
            prompt += "".join(row) + "\n"

        prompt += (
            f"\nYou are at row {y + 1}, column {x + 1}. Inventory: {inventory}\n"
            f"Last feedback: {feedback}\n"
            "Around you:\n"
        )

        directions = ["up", "down", "left", "right"]
        for direction in directions:
            if self._is_wall(grid_rows, x, y, direction):
                prompt += f"- {direction}: wall\n"
            else:
                prompt += f"- {direction}: open floor\n"

        prompt += (
            "Open directions you have NOT visited yet: "
            f"{', '.join(self._unvisited_directions(x, y))}\n"
            f"Distinct cells visited so far: {len(set(self.episode_record))}\n"
            "Your recent moves (action -> result):\n"
        )

        for move in self.episode_record[-10:]:
            prompt += f"{move}\n"

        prompt += (
            "\nLONG-TERM MEMORY (from your memory module — this persists across attempts):\n"
            f"Map memory: you have visited {self.memory.get('map_memory', 0)} distinct cells of this level across all attempts.\n"
            "Hard facts your module recorded (the world's own words — trust these):\n"
        )

        for entry in self.memory["entries"]:
            prompt += f"- {entry['evidence_quote']}\n"

        prompt += (
            "\nRules for moving:\n"
            "- If feedback says a wall blocks you, that direction is a wall from that cell. Never repeat a blocked move.\n"
            "- Prefer directions listed as not visited yet. Explore new cells instead of pacing back and forth between two cells.\n"
            "Reply with exactly ONE action word: up, down, left, or right.\n"
        )

        # Get the model's response
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.last_action = self._parse_action(response)

        return self.last_action

    def _format_memory_entries(self):
        formatted_entries = []
        for entry in self.memory["entries"]:
            formatted_entries.append(
                f"Source ID: {entry['source_id']}, Kind: {entry['kind']}, "
                f"Statement: {entry['statement']}, Evidence Quote: {entry['evidence_quote']}, "
                f"Tags: {', '.join(entry['tags'])}"
            )
        return "\n".join(formatted_entries)

    def _is_wall(self, grid_rows, x, y, direction):
        if direction == "up":
            return y == 0 or grid_rows[y - 1][x] == "#"
        elif direction == "down":
            return y == len(grid_rows) - 1 or grid_rows[y + 1][x] == "#"
        elif direction == "left":
            return x == 0 or grid_rows[y][x - 1] == "#"
        elif direction == "right":
            return x == len(grid_rows[y]) - 1 or grid_rows[y][x + 1] == "#"
        return False

    def _unvisited_directions(self, x, y):
        unvisited = []
        if not any("did up" in move for move in self.episode_record):
            unvisited.append("up")
        if not any("did down" in move for move in self.episode_record):
            unvisited.append("down")
        if not any("did left" in move for move in self.episode_record):
            unvisited.append("left")
        if not any("did right" in move for move in self.episode_record):
            unvisited.append("right")
        return unvisited

    def _parse_action(self, response):
        actions = ["up", "down", "left", "right", "wait"]
        words = response.split()
        for word in reversed(words):
            if word in actions:
                return word
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
