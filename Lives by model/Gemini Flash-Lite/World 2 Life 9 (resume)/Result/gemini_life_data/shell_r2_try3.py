import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.record = []
        self.visited = set()
        self.last_pos = None
        self.stuck_count = 0
        self.prev_pos = None

    def act(self, obs):
        grid_text, pos = _parse_grid(obs)
        
        # Track position changes for stuck-breaker
        if self.last_pos == pos:
            self.stuck_count += 1
        else:
            self.stuck_count = 0
        self.prev_pos = self.last_pos
        self.last_pos = pos

        self.visited.add(pos)

        feedback = obs.get("feedback", "None")
        steps = obs.get("steps", 0)
        inventory = obs.get("inventory", [])

        # Format memory entries completely (Rule 2 & 10)
        memory_entries = self.memory.get("entries", [])
        memory_str = "\n".join([f"- {m.get('source_id')}: {m.get('content')}" for m in memory_entries])

        # Format record for prompt (Rule 1)
        record_str = "\n".join([f"at {r['pos']} did {r['action']} -> {r['feedback']}" for r in self.record]) if self.record else "None yet."

        prompt = f"""You are navigating a maze.
Current Position: {pos}
Inventory: {inventory}
Steps taken: {steps}
Last Feedback: {feedback}
Previous Position: {self.prev_pos}

Visited Cells Count: {len(self.visited)}
Full Episode Record (Rule 1):
{record_str}

All Memory Entries (Rule 10):
{memory_str}

Instructions:
1. Think in a few short lines: name your current location, what you hold, which memory entries matter now (cite source_id or say 'no entry applies'), name your target cell, and outline your plan to sweep unvisited cells.
2. After any refusal, name the memory entry that says what the refused thing needs, or state plainly that no entry says it.
3. End your reply with exactly one action word on the final line alone (up, down, left, right, or wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract last action word from reply
        action = "wait"
        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        if lines:
            last_line_words = re.findall(r'\b(up|down|left|right|wait)\b', lines[-1].lower())
            if last_line_words:
                action = last_line_words[-1]
            else:
                all_words = re.findall(r'\b(up|down|left|right|wait)\b', reply.lower())
                if all_words:
                    action = all_words[-1]

        # Rule 6: Do not step straight back to the cell you just came from unless no other move is possible.
        if self.prev_pos is not None:
            px, py = self.prev_pos
            cx, cy = pos
            inverse_move = None
            if px == cx + 1 and py == cy:
                inverse_move = "left"
            elif px == cx - 1 and py == cy:
                inverse_move = "right"
            elif px == cx and py == cy + 1:
                inverse_move = "up"
            elif px == cx and py == cy - 1:
                inverse_move = "down"
            
            if action == inverse_move:
                # Pick an alternative valid orthogonal direction if possible
                for alt in ["up", "down", "left", "right"]:
                    if alt != inverse_move:
                        action = alt
                        break

        # Stuck-breaker (Rule 12): if stuck for 4 steps, force a different move
        if self.stuck_count >= 4:
            valid_dirs = ["up", "down", "left", "right"]
            action = valid_dirs[self.stuck_count % len(valid_dirs)]
            self.stuck_count = 0

        # Update local record of THIS episode (Rule 1) - store WORLD feedback, not the word said.
        # We append after action is chosen, but feedback corresponds to the PREVIOUS step's action results.
        # Wait, Rule 1 says: "one short line per step - where you were and what the WORLD answered (obs['feedback']), not the word you said."
        # We record the position *before* the move and the resulting feedback.
        self.record.append({
            "pos": pos,
            "action": action,
            "feedback": feedback
        })

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)