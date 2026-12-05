import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.history = []

    def act(self, obs):
        parsed = _parse_grid(obs)
        if isinstance(parsed, dict):
            my_pos = parsed.get("player", (0, 0))
        else:
            my_pos = (0, 0)
        
        feedback = obs.get("feedback", "None")
        if self.history:
            last_entry = self.history[-1]
            last_entry["world_answer"] = feedback

        self.history.append({
            "pos": my_pos,
            "action": None,
            "world_answer": None,
            "source_id": None
        })

        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        # Count actual visited states and steps from our own record
        visited_positions = {h["pos"] for h in self.history if h["pos"] is not None}
        cells_visited_count = len(visited_positions)
        recorded_steps_count = len([h for h in self.history[:-1] if h["action"] is not None])

        record_lines = []
        for i, h in enumerate(self.history[:-1]):
            record_lines.append(f"  at {h['pos']} did {h['action']} -> {h['world_answer']}")
        record_str = "\n".join(record_lines) if record_lines else "  (No previous steps in this episode yet)"

        entries = self.memory.get("entries", [])
        mem_lines = []
        for e in entries:
            sid = e.get("source_id", "unknown")
            full_repr = json.dumps(e)
            mem_lines.append(f"[{sid}] {full_repr}")
        mem_str = "\n".join(mem_lines)

        prompt = f"""You are an autonomous grid agent navigating a map. Avoid repeating walls or oscillating back and forth between adjacent cells. Look ahead at the grid text:
{grid_text}

CURRENT STATE:
Position: {my_pos}
Inventory: {inventory}
Steps taken (from record): {recorded_steps_count}
Unique cells visited (from record): {cells_visited_count}
Last feedback: {feedback}

EPISODE RECORD SO FAR:
{record_str}

AVAILABLE MEMORY ENTRIES (Must show all whole):
{mem_str}

INSTRUCTIONS:
1. Think in a few short lines: state your position, inventory, relevant memory entries (name their source_id or say 'no entry applies'), and your plan to explore unvisited tiles and avoid loops.
2. Name the source_id of the memory entry you are acting on, or say 'no entry applies'. If the world's answer surprised you, name which entry was wrong.
3. END the reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        action = "wait"
        source_id_used = "no entry applies"
        
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        if lines:
            last_line = lines[-1]
            words = last_line.split()
            if words:
                candidate = words[-1].lower()
                candidate = re.sub(r'[^a-z]', '', candidate)
                if candidate in ["up", "down", "left", "right", "wait"]:
                    action = candidate

        for line in lines:
            lower_line = line.lower()
            for e in entries:
                sid = e.get("source_id", "")
                if sid and sid.lower() in lower_line:
                    source_id_used = sid

        self.history[-1]["action"] = action
        self.history[-1]["source_id"] = source_id_used

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)