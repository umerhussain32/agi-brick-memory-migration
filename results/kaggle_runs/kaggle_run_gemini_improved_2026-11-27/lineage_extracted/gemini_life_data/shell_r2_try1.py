import re
import json
import collections
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_log = []

    def act(self, obs):
        feedback = obs.get("feedback", "None")
        steps = obs.get("steps", 0)
        
        # Determine current position from grid
        grid_text = obs.get("grid", "")
        parsed = _parse_grid(obs)
        pos = parsed.get("agent_pos", (0, 0))

        # Record last step outcome if we have a log and a previous position/action
        if self.episode_log and "action" in self.episode_log[-1]:
            self.episode_log[-1]["feedback"] = feedback

        # Start a new log entry for this step
        current_step_record = {
            "pos": pos,
            "steps": steps,
            "feedback": feedback
        }
        
        # Keep short term record bounded to last 15 items to avoid memory bloat
        if len(self.episode_log) >= 15:
            self.episode_log.pop(0)

        # Build prompt showing whole memory entries (statement/rule AND evidence)
        mem_str = ""
        for entry in self.memory.get("entries", []):
            if "content" in entry and "evidence_quote" in entry:
                mem_str += f"- Rule: {entry['content']} | Evidence: \"{entry['evidence_quote']}\"\n"
            elif "text" in entry:
                mem_str += f"- Fact: {entry['text']}\n"

        # Build episode history from our own record
        history_str = ""
        for entry in self.episode_log:
            if "action" in entry:
                history_str += f"  at {entry['pos']} did {entry['action']} -> {entry.get('feedback', 'None')}\n"

        grid_lines = grid_text.strip().split("\n")
        local_view = "\n".join(grid_lines[:15]) # bounded local view

        prompt = f"""You are an autonomous agent navigating a grid world.
Current Position: {pos}
Inventory: {obs.get('inventory', [])}
Steps taken: {steps}
Last Feedback: {feedback}

LOCAL GRID:
{local_view}

RELEVANT MEMORY (Rule & Evidence together):
{mem_str}

EPISODE RECORD:
{history_str}

Instructions:
1. Think in a few short lines about where you are, what you hold, which memory entries matter, and your plan.
2. END the reply with exactly one action word on the final line, alone (up/down/left/right/wait).
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract action
        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        action = "wait"
        valid_actions = {"up", "down", "left", "right", "wait"}
        
        # Scan from bottom up for a valid action word
        for line in reversed(lines):
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
            if tokens:
                action = tokens[-1]
                break

        # Record action taken for the current step
        current_step_record["action"] = action
        self.episode_log.append(current_step_record)

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)