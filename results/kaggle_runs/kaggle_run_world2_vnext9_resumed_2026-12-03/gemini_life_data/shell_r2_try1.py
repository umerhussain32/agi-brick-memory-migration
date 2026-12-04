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
        self.visited = set()
        self.last_pos = None
        self.stuck_count = 0

    def act(self, obs):
        grid_text, pos = _parse_grid(obs)
        steps = obs.get("steps", 0)
        inventory = obs.get("inventory", [])
        feedback = obs.get("feedback", "None")

        # Record last step outcome if we have a previous position
        if self.last_pos is not None:
            self. episode_record.append(f"at {self.last_pos} did {self.last_action} -> {feedback}")

        # Update visited and stuck count
        self.visited.add(pos)
        if self.last_pos == pos:
            self.stuck_count += 1
        else:
            self.stuck_count = 0
        self.last_pos = pos

        # Stuck breaker (Rule 12): force untried direction if stuck >= 4
        if self.stuck_count >= 4:
            valid_actions = []
            r, c = pos
            # Check neighbors based on grid_text
            lines = grid_text.splitlines()
            # simple check for open directions
            for dr, dc, act_word in [(-1, 0, "up"), (1, 0, "down"), (0, -1, "left"), (0, 1, "right")]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < len(lines) and 0 <= nc < len(lines[nr]):
                    if lines[nr][nc] != '#':
                        valid_actions.append(act_word)
            
            # Pick one that isn't the immediate reverse or just rotate
            for a in valid_actions:
                if a != getattr(self, 'last_action', None):
                    self.last_action = a
                    return a
            if valid_actions:
                self.last_action = valid_actions[0]
                return valid_actions[0]

        # Format whole memory entries (Rule 2 & 10)
        entries = self.memory.get("entries", [])
        memory_str = "\n".join([f"- {e.get('source_id', 'unknown')}: {e.get('content', '')}" for e in entries])

        # Format record (Rule 1 & 4)
        record_str = "\n".join(self.episode_record[-15:]) if self.episode_record else "No previous steps yet."
        total_steps_counted = len(self.episode_record)
        total_visited_counted = len(self.visited)

        prompt = f"""You are an agent navigating a gridworld.
Current Position: {pos}
Inventory: {inventory}
Steps recorded: {total_steps_counted}
Cells visited: {total_visited_counted}
Last Feedback: {feedback}

Memory Entries (show whole):
{memory_str}

Recent Record:
{record_str}

Think first in a few short lines:
- Where you are and what you hold.
- Which memory entries matter now (cite source_id) or state 'no entry applies'.
- Your target cell and plan.
End your reply with exactly one action word (up/down/left/right/wait) on the final line, alone."""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the final line or last whole action word (Rule 3)
        lines = [l.strip() for l in reply.splitlines() if l.strip()]
        chosen_action = "wait"
        valid_words = {"up", "down", "left", "right", "wait"}
        
        if lines:
            # Check last line first
            last_line_tokens = re.findall(r'\b(up|down|left|right|wait)\b', lines[-1].lower())
            if last_line_tokens:
                chosen_action = last_line_tokens[-1]
            else:
                # Search all lines backwards
                for line in reversed(lines):
                    tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if tokens:
                        chosen_action = tokens[-1]
                        break

        self.last_action = chosen_action
        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)