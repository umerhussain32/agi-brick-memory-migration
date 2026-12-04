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
        
        # Build the short-term record of this episode
        log_lines = []
        if not self.episode_log:
            log_lines.append("No steps taken yet in this episode.")
        else:
            for item in self.episode_log:
                log_lines.append(f"at {item['pos']} did {item['action']} -> {item['feedback']}")
        log_str = "\n".join(log_lines)

        # Retrieve memory entries with evidence
        memory_entries = self.memory.get("entries", [])
        mem_str_list = []
        for entry in memory_entries:
            if "rule" in entry and "content" in entry:
                mem_str_list.append(f"- [{entry.get('source_id', 'unknown')}] Rule: {entry['rule']} | Evidence: {entry['content']}")
            elif "text" in entry:
                mem_str_list.append(f"- [{entry.get('source_id', 'unknown')}] Fact: {entry['text']}")
            else:
                mem_str_list.append(f"- [{entry.get('source_id', 'unknown')}] {json.dumps(entry)}")
        memory_text = "\n".join(mem_str_list)

        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "None")

        prompt = f"""You are an intelligent agent navigating a grid world.
Current Position: {pos}
Inventory: {inventory}
Steps Taken: {steps}
Last Feedback: {feedback}

Grid Map (@ is you):
{grid_text}

Short-term Record of This Episode:
{log_str}

Available Memory:
{memory_text}

Instructions:
Think first in a short paragraph about your current location, inventory, relevant memory entries, and your plan.
End your reply with exactly one action word on the final line, alone. Valid actions are: up, down, left, right, wait.
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        # Extract the action from the final line or last whole action word
        action = "wait"
        lines = [line.strip() for line in reply.strip().split("\n") if line.strip()]
        if lines:
            last_line = lines[-1].lower()
            tokens = re.findall(r'\b(up|down|left|right|wait)\b', last_line)
            if tokens:
                action = tokens[-1]
            else:
                # Fallback: search all lines from the end
                found = False
                for line in reversed(lines):
                    tokens = re.findall(r'\b(up|down|left|right|wait)\b', line.lower())
                    if tokens:
                        action = tokens[-1]
                        found = True
                        break
                if not found:
                    action = "wait"

        # Log the step with position, action, and the world's feedback (obs["feedback"])
        self.episode_log.append({
            "pos": pos,
            "action": action,
            "feedback": feedback
        })

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)