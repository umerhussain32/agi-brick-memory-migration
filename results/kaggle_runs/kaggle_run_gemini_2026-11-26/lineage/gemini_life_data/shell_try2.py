import re
import json
from collections import defaultdict
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory
        self.model_calls = 0
        self.episode_history = []  # list of tuples: (pos_str, feedback_str)

    def act(self, obs):
        parsed = _parse_grid(obs)
        pos = parsed.get("pos", (0, 0)) if isinstance(parsed, dict) else (0, 0)
        
        # If there is feedback from the previous step, record it with the previous position, 
        # but for the very first step or when feedback updates, we track it.
        feedback = obs.get("feedback", "None")
        
        # Build prompt showing memory entries wholly (rule/content + trigger/evidence)
        memory_str = ""
        if isinstance(self.memory, dict) and "entries" in self.memory:
            for entry in self.memory["entries"]:
                # Show whole entry: statement/rule AND evidence/trigger/content
                rule_text = entry.get("rule") or entry.get("text") or entry.get("content", "")
                trigger_text = entry.get("trigger") or entry.get("source_id", "")
                memory_str += f"- [{trigger_text}] {rule_text}\n"
        elif isinstance(self.memory, list):
            for entry in self.memory:
                if isinstance(entry, dict):
                    memory_str += f"- {json.dumps(entry)}\n"
                else:
                    memory_str += f"- {str(entry)}\n"

        # Format short-term record of this episode
        history_str = ""
        if self.episode_history:
            for h_pos, h_fb in self.episode_history:
                history_str += f"  at {h_pos} -> {h_fb}\n"
        else:
            history_str = "  (No steps taken yet in this episode)\n"

        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)

        prompt = f"""You are an intelligent gridworld agent.
Current position: {pos}
Inventory: {inventory}
Steps taken: {steps}
Last world feedback: {feedback}

=== RELEVANT MEMORY (Whole entries with evidence) ===
{memory_str}
=== CURRENT EPISODE RECORD ===
{history_str}
=== GRID ===
{grid_text}

Instructions:
1. Think in a few short lines about your current position, inventory, relevant memory entries, and your plan.
2. End your entire reply with exactly one action word on the final line, alone (choices: up, down, left, right, wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Extract action from the final line's whole action word (or last whole action word)
        valid_actions = {"up", "down", "left", "right", "wait"}
        chosen_action = "wait"

        if isinstance(reply, str):
            lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
            found = False
            # Search from bottom to top for a valid action word
            for line in reversed(lines):
                # Clean line of punctuation
                words = re.findall(r'\b[a-zA-Z]+\b', line.lower())
                for w in reversed(words):
                    if w in valid_actions:
                        chosen_action = w
                        found = True
                        break
                if found:
                    break

        # Record this step's position and the world's feedback (obs["feedback"])
        # Note: rule 1 requires recording where you were and what the WORLD answered, not the word you said.
        self.episode_history.append((str(pos), feedback))

        return chosen_action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)