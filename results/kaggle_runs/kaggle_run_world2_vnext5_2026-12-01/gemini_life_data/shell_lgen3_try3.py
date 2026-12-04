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

    def act(self, obs):
        grid_text, pos = _parse_grid(obs)
        steps = obs.get("steps", 0)
        feedback = obs.get("feedback", "")
        inventory = obs.get("inventory", [])

        if self.last_pos is not None:
            if len(self.episode_record) > 0:
                self.episode_record[-1]["world_answer"] = feedback

        self.episode_record.append({
            "pos": pos,
            "action": None,
            "world_answer": None
        })

        self.visited.add(pos)

        memory_entries = self.memory.get("entries", [])
        mem_str_list = []
        for m in memory_entries:
            sid = m.get("source_id", "unknown")
            summary = m.get("rule_summary", m.get("fact_text", ""))
            evidence = m.get("evidence", "")
            if evidence:
                mem_str_list.append(f"[{sid}] {summary} | Evidence: {evidence}")
            else:
                mem_str_list.append(f"[{sid}] {summary}")
        mem_block = "\n".join(mem_str_list)

        rec_lines = []
        for r in self.episode_record[:-1]:
            p = r["pos"]
            act = r["action"]
            ans = r["world_answer"]
            rec_lines.append(f"  at {p} did {act} -> {ans}")
        record_block = "\n".join(rec_lines) if rec_lines else "  (none yet)"

        inv_str = ", ".join(inventory) if inventory else "nothing"

        visited_list = sorted(list(self.visited))
        visited_count = len(self.visited)

        prompt = f"""You are an autonomous explorer. Avoid looping. Move purposefully toward unexplored territory, doors, keys, or exits.
Current Position: {pos}
Inventory: {inv_str}
Steps taken: {steps}
Last Feedback: {feedback}

VISITED CELLS COUNT: {visited_count}
VISITED SET SO FAR: {visited_list}

YOUR RECORD OF THIS EPISODE (positions, actions, world answers):
{record_block}

ALL MEMORY ENTRIES (Rule 6: show every entry whole):
{mem_block}

Instructions:
1. Think in a few short lines: state where you are, what you hold, which memory entry (by source_id, or 'no entry applies') you are acting on, and your plan.
2. If the world's answer surprised you, state which entry was wrong.
3. End your reply with exactly one action word on the final line alone (up/down/left/right/wait).
"""

        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1

        action = "wait"
        lines = [l.strip() for l in reply.strip().split("\n") if l.strip()]
        if lines:
            last_line = lines[-1]
            words = last_line.split()
            for w in reversed(words):
                cleaned = re.sub(r"[^a-zA-Z]", "", w).lower()
                if cleaned in ["up", "down", "left", "right", "wait"]:
                    action = cleaned
                    break
            if action == "wait":
                for line in reversed(lines):
                    for w in reversed(line.split()):
                        cleaned = re.sub(r"[^a-zA-Z]", "", w).lower()
                        if cleaned in ["up", "down", "left", "right", "wait"]:
                            action = cleaned
                            break
                    if action != "wait":
                        break

        self.episode_record[-1]["action"] = action
        self.last_pos = pos
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)