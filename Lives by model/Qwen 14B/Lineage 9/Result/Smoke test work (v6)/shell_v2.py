
import re
from agents import _parse_grid

class Agent:
    # PROTOCOL V6-compliant canned shell (test double for a healthy shell):
    # shows every memory entry WHOLE (statement + evidence quote), asks the
    # mind to think in a few short lines and end with the action word alone
    # on the final line, and parses the action from the FINAL line.
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory or {}
        self.model_calls = 0
        self.episode_history = []

    def act(self, obs):
        grid_rows, (x, y) = _parse_grid(obs)
        self.episode_history.append(f"at ({x}, {y}) -> {obs.get('feedback', '')}")
        entries = self.memory.get("entries", []) if isinstance(self.memory, dict) else []
        mem = "\n".join(
            "Memory: " + str(e.get("statement", "")) + " | Evidence: " + str(e.get("evidence_quote", ""))
            for e in entries if isinstance(e, dict))
        prompt = ("Grid:\n" + "\n".join("".join(r) for r in grid_rows)
                  + "\nYou are at (%d, %d). Inventory: " % (x, y) + str(obs.get("inventory", []))
                  + "\n" + mem
                  + "\nYour steps so far:\n" + "\n".join(self.episode_history[-5:])
                  + "\nThink in a few short lines first: where you are, what you hold, what you plan."
                  + "\nEnd your reply with exactly one action word on the final line, alone: up, down, left, right or wait.")
        reply = str(self.model_fn(prompt, max_new_tokens=160, temperature=0.1))
        self.model_calls += 1
        lines = [ln for ln in reply.strip().splitlines() if ln.strip()]
        tail = lines[-1].lower() if lines else ""
        m = re.findall(r"\b(up|down|left|right|wait)\b", tail)
        if m:
            return m[-1]
        m = re.findall(r"\b(up|down|left|right|wait)\b", reply.lower())
        return m[-1] if m else "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
