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
        parsed = _parse_grid(obs)
        pos = parsed.get("pos", (0, 0))
        
        # Build history log text
        history_lines = []
        for entry in self.episode_log:
            history_lines.append(f"at {entry['pos']} did {entry['action']} -> {entry['feedback']}")
        history_text = "\n".join(history_lines) if history_lines else "None yet."

        # Format memory entries with both statement/rule AND evidence together
        mem_entries = self.memory.get("entries", [])
        formatted_memories = []
        for entry in mem_entries:
            if "mechanic" in entry and "verbatim_evidence" in entry:
                formatted_memories.append(f"- [{entry.get('source_id', 'unknown')}] {entry['condition']}: {entry['mechanic']} | Evidence: \"{entry['verbatim_evidence']}\"")
            elif "content" in entry:
                formatted_memories.append(f"- [{entry.get('source_id', 'unknown')}] Fact: {entry['content']}")
        memory_text = "\n".join(formatted_memories) if formatted_memories else "No memories available."

        grid_str = obs.get("grid", "")
        inventory_list = obs.get("inventory", [])
        steps_val = obs.get("steps", 0)
        feedback_val = obs.get("feedback", "None")

        prompt = f"""You are an autonomous agent navigating a gridworld.
Current Position: {pos}
Inventory: {inventory_list}
Steps taken: {steps_val}
Last Feedback: {feedback_val}

GRID MAP:
{grid_str}

EPISODE RECORD (Steps and World Answers):
{history_text}

RELEVANT MEMORIES (Rules and Evidence):
{memory_text}

Instructions:
1. Think first in a few short lines: state where you are, what you hold, which memory entries matter now, and your plan.
2. End your reply with exactly one action word on the final line, alone. Choose from: up, down, left, right, wait.
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from the last line (or find valid action word)
        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        action = "wait"
        valid_actions = {"up", "down", "left", "right", "wait"}
        
        if lines:
            # Check last line first
            last_tokens = re.findall(r'\b(up|down|left|right|wait)\b', lines[-1].lower())
            if last_tokens:
                action = last_tokens[-1]
            else:
                # Fallback: scan all lines from bottom to top
                found = False
                for line in reversed(lines):
                    tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if tokens:
                        action = tokens[-1]
                        found = True
                        break

        # Log this step (storing position, action, and the world's feedback, NOT the action word as feedback)
        self.episode_log.append({
            "pos": pos,
            "action": action,
            "feedback": feedback_val
        })

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)