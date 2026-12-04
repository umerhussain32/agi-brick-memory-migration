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
        grid_text = obs.get("grid", "")
        parsed = _parse_grid(obs)
        my_pos = parsed.get("player", (0, 0))
        inventory = obs.get("inventory", [])
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "None")

        if self.episode_record:
            self.episode_record[-1]["feedback"] = feedback

        self.episode_record.append({
            "pos": my_pos,
            "action": None,
            "feedback": None
        })

        history_lines = []
        for i, entry in enumerate(self.episode_record[:-1]):
            history_lines.append(f"  at {entry['pos']} did {entry['action']} -> {entry['feedback']}")
        history_str = "\n".join(history_lines) if history_lines else "  (none yet)"

        mem_entries = self.memory.get("entries", [])
        mem_lines = []
        for m in mem_entries:
            sid = m.get("source_id", "unknown")
            if "content" in m:
                text = m["content"]
            else:
                text = m.get("text", "")
            mem_lines.append(f"- [{sid}] {text}")
        mem_str = "\n".join(mem_lines)

        prompt = f"""You are navigating a grid environment as '@'.
Current position: {my_pos}
Inventory: {inventory}
Steps taken: {steps}
Last feedback: {feedback}

MY EPISODE RECORD:
{history_str}

AVAILABLE MEMORY ENTRIES (Rule 6: all entries shown whole):
{mem_str}

Instructions:
1. Think in a few short lines: state your position, inventory, which memory entries matter now (name the source_id or say 'no entry applies'), and your plan. If surprised, state which entry was wrong (Rule 7).
2. Count cells visited or steps ONLY from your own record (Rule 4).
3. End your reply with exactly one action word on the final line alone (up/down/left/right/wait).
"""

        self.model_calls += 1
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)

        action = "wait"
        words_found = []
        for line in reply.strip().split("\n"):
            line_clean = line.strip()
            if line_clean in ["up", "down", "left", "right", "wait"]:
                words_found.append(line_clean)
            else:
                parts = line_clean.split()
                for p in parts:
                    p_clean = p.strip(".,!?")
                    if p_clean in ["up", "down", "left", "right", "wait"]:
                        words_found.append(p_clean)

        if words_found:
            action = words_found[-1]

        self.episode_record[-1]["action"] = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)