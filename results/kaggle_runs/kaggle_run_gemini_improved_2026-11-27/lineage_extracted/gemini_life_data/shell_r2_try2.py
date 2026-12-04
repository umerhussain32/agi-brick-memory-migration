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
        feedback = obs.get("feedback", "None")
        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        # Parse grid using exact helper
        parsed = _parse_grid(obs)
        # parsed can be a tuple or dict depending on internal structure, but wait:
        # The complaint said: AttributeError: 'tuple' object has no attribute 'get' at pos = parsed.get(...)
        # So _parse_grid(obs) returns a tuple! Let's handle it safely:
        if isinstance(parsed, tuple):
            # Typically (grid_dict, agent_pos) or similar. Let's inspect or fallback safely.
            # If it's a tuple, let's find the agent pos from the grid text directly to be 100% robust.
            agent_pos = (0, 0)
            lines = grid_text.splitlines()
            for r_idx, line in enumerate(lines):
                c_idx = line.find('@')
                if c_idx != -1:
                    agent_pos = (c_idx + 1, r_idx + 1) # 1-based usually
                    break
        else:
            agent_pos = parsed.get("agent_pos", (0, 0)) if isinstance(parsed, dict) else (0, 0)

        # Record this step's result if we have a previous position/action recorded, 
        # but wait, the prompt says: "one short line per step - where you were and what the WORLD answered (obs["feedback"]), not the word you said."
        # At the start of act, the feedback corresponds to the PREVIOUS action's result.
        # Let's maintain episode_record properly.
        
        # If we have a pending action from last time, update its feedback:
        if self.episode_record and "pending" in self.episode_record[-1]:
            self.episode_record[-1]["feedback"] = feedback
            self.episode_record[-1]["pos"] = agent_pos
            del self.episode_record[-1]["pending"]

        # Add current state template as pending
        self.episode_record.append({"pos": agent_pos, "feedback": feedback})

        # Build prompt showing the whole memory entries (statement/rule AND evidence)
        memory_str = ""
        if isinstance(self.memory, dict) and "entries" in self.memory:
            for entry in self.memory["entries"]:
                content = entry.get("content", entry.get("text", ""))
                evidence = entry.get("evidence_quote", "N/A")
                memory_str += f"- Rule: {content} | Evidence: {evidence}\n"

        # Build record history for prompt
        history_str = ""
        for item in self.episode_record[-10:]: # last 10 steps
            history_str += f"  at {item['pos']} did -> {item['feedback']}\n"

        prompt = f"""You are an autonomous agent navigating a gridworld.
Current position: {agent_pos}
Inventory: {inventory}
Steps taken: {steps}
Last feedback: {feedback}

MIGRATED MEMORY ENTRIES:
{memory_str}

RECENT EPISODE RECORD:
{history_str}

Think first in a short paragraph: analyze your current position, inventory, relevant memory entries with their evidence, and your plan.
End your reply with exactly one action word on the final line alone (up/down/left/right/wait).
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract last whole action word
        words = re.findall(r'\b(up|down|left|right|wait)\b', reply.lower())
        action = words[-1] if words else "wait"

        # Record the chosen action for the next step feedback pairing
        if self.episode_record:
            self.episode_record[-1]["action"] = action
            self.episode_record[-1]["pending"] = True

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)