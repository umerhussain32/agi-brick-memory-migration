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
        pos = parsed.get("player", (0, 0))
        grid_text = obs.get("grid", "")
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "None")

        # Record this step's world feedback if we have previous action context
        # But wait, history records where we were and what the WORLD answered.
        # At act time, we are at `pos`, and the previous step's feedback is `feedback`.
        if self.history:
            # Update the last history entry with the world's answer if not already set, or append a new line
            pass

        # Format history
        history_lines = []
        for h in self.history[-30:]:  # Keep short term
            history_lines.append(f"at {h['pos']} did {h['action']} -> {h['feedback']}")
        history_str = "\n".join(history_lines) if history_lines else "None yet."

        # Format memory entries (Rule 2 & 6: Show EVERY memory entry whole)
        entries = self.memory.get("entries", [])
        mem_lines = []
        for entry in entries:
            sid = entry.get("source_id", "unknown")
            content = entry.get("content") or entry.get("text") or str(entry)
            mem_lines.append(f"[{sid}] {content}")
        mem_str = "\n".join(mem_lines)

        prompt = f"""You are an intelligent gridworld agent.
Current Position: {pos}
Inventory: {inventory}
Steps taken: {steps}
Last Feedback from World: {feedback}

MY SHORT-TERM RECORD OF THIS EPISODE:
{history_str}

GIVEN MEMORY ENTRIES (Rule 6 - all shown whole):
{mem_str}

Instructions:
1. Think first in a few short lines: state where you are, what you hold, which memory entry matters now (or 'no entry applies'), and your plan.
2. Rule 7: Name the memory entry you are acting on (its source_id) or 'no entry applies'. If surprised, say which entry was wrong.
3. END the reply with exactly one action word (up/down/left/right/wait) on the final line, alone.
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        # Parse action from final line
        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        action = "wait"
        if lines:
            last_line = lines[-1]
            words = re.findall(r'\b(up|down|left|right|wait)\b', last_line.lower())
            if words:
                action = words[-1]

        # Record current position and the feedback we will receive (or feedback from this step)
        # Rule 1: one short line per step - where you were and what the WORLD answered (obs["feedback"])
        self.history.append({
            "pos": pos,
            "action": action,
            "feedback": feedback
        })

        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)