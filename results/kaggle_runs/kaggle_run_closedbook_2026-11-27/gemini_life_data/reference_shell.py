
import re
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.entries = memory.get("entries", []) if isinstance(memory, dict) else []
        self.record = []
        self.visited = set()
        self.last_action = None
        self.model_calls = 0

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        self.visited.add(pos)
        if self.last_action is not None:
            self.record.append(f"did {self.last_action} -> {obs['feedback']}")
        rows = [list(r) for r in grid]
        rows[pos[1]][pos[0]] = "@"
        grid_txt = "\n".join("".join(r) for r in rows)
        mem_txt = "\n".join(
            f"- {e.get('statement') or e.get('rule') or ''} | Evidence: {e.get('evidence_quote', '')}"
            for e in self.entries) or "(empty memory)"
        rec_txt = "\n".join(self.record[-10:]) or "(start)"
        prompt = f"""You are playing a grid-world game. Reach the exit E.
GRID:
{grid_txt}
INVENTORY: {obs['inventory']}
FEEDBACK: {obs['feedback']}
Memory entries (whole):
{mem_txt}
Your recent moves (action -> result):
{rec_txt}
Cells visited: {len(self.visited)}
Think in a few short lines: where you are, what you hold, which memory entries matter now, your plan.
END your reply with exactly one action word on the final line, alone: up, down, left, right or wait."""
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1
        words = re.findall(r"\b(up|down|left|right|wait)\b", (reply or "").lower())
        action = words[-1] if words else "wait"
        self.last_action = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
