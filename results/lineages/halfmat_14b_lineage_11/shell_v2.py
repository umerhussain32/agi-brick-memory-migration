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
        grid_rows, (x, y) = _parse_grid(obs["grid"])
        inventory = obs["inventory"]
        feedback = obs.get("feedback", "")
        
        # Update episode record
        self.episode_record.append(f"({x}, {y}) -> {feedback}")
        
        # Format memory entries
        memory_entries = "\n".join([f"Statement: {entry['statement']}\nEvidence: {entry['evidence_quote']}" for entry in self.memory["entries"]])
        
        # Format episode record
        episode_record_str = "\n".join(self.episode_record[-10:])  # Show last 10 steps
        
        # Create prompt
        prompt = (
            f"You are playing a grid-world game. Symbols: @ you, # wall, . floor,\n"
            f"S start, E exit, r/b/g keys, R/B/G locked doors, o shield orb, * gem,\n"
            f"~ ember floor, p portal. Some rules of this world are hidden; your memory\n"
            f"notes and the feedback messages tell you what you have learned.\n"
            f"Goal: reach the exit E. Stepping on an item picks it up.\n\n"
            f"Memory notes:\n{memory_entries}\n\n"
            f"Grid:\n{obs['grid']}\n\n"
            f"You are at row {y + 1}, column {x + 1}. Inventory: {inventory}\n"
            f"Last feedback: {feedback}\n"
            f"Around you:\n"
            f"- up: {'wall' if grid_rows[y - 1][x] == '#' else 'open floor'}\n"
            f"- down: {'wall' if grid_rows[y + 1][x] == '#' else 'open floor'}\n"
            f"- left: {'wall' if grid_rows[y][x - 1] == '#' else 'open floor'}\n"
            f"- right: {'wall' if grid_rows[y][x + 1] == '#' else 'open floor'}\n\n"
            f"Open directions you have NOT visited yet: {self.get_unvisited_directions(obs)}\n"
            f"Distinct cells visited so far: {len(set((rx, ry) for ry, row in enumerate(grid_rows) for rx, cell in enumerate(row) if cell != '#'))}\n"
            f"Your recent moves:\n{episode_record_str}\n\n"
            f"LONG-TERM MEMORY (from your memory module — this persists across attempts):\n"
            f"Map memory: you have visited 0 distinct cells of this level across all attempts.\n\n"
            f"Rules for moving:\n"
            f"- If feedback says a wall blocks you, that direction is a wall from that cell. Never repeat a blocked move.\n"
            f"- Prefer directions listed as not visited yet. Explore new cells instead of pacing back and forth between two cells.\n\n"
            f"Think about your current situation and plan your next move.\n\n"
            f"Reply with exactly ONE action word: up, down, left, right, or wait."
        )
        
        # Call the model
        response = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1
        
        # Extract the action word
        action = self.extract_action(response)
        return action

    def get_unvisited_directions(self, obs):
        grid_rows, (x, y) = _parse_grid(obs["grid"])
        unvisited = []
        if grid_rows[y - 1][x] != '#' and not any(f"({x}, {y - 1}) ->" in step for step in self.episode_record):
            unvisited.append("up")
        if grid_rows[y + 1][x] != '#' and not any(f"({x}, {y + 1}) ->" in step for step in self.episode_record):
            unvisited.append("down")
        if grid_rows[y][x - 1] != '#' and not any(f"({x - 1}, {y}) ->" in step for step in self.episode_record):
            unvisited.append("left")
        if grid_rows[y][x + 1] != '#' and not any(f"({x + 1}, {y}) ->" in step for step in self.episode_record):
            unvisited.append("right")
        return unvisited

    def extract_action(self, response):
        action_words = ["up", "down", "left", "right", "wait"]
        words = re.findall(r'\b\w+\b', response)
        for word in reversed(words):
            if word in action_words:
                return word
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
