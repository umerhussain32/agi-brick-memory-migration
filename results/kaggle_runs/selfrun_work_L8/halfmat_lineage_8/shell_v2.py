
import re
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory or {}
        self.model_calls = 0

    def act(self, obs):
        entries = self.memory.get("entries", []) if isinstance(self.memory, dict) else []
        mem = "\n".join(str(e.get("statement", "")) for e in entries if isinstance(e, dict))
        prompt = ("Grid:\n" + str(obs.get("grid", "")) + "\nInventory: " + str(obs.get("inventory", []))
                  + "\nMemory:\n" + mem + "\nReply with one action word: up, down, left, right or wait.")
        reply = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        m = re.findall(r"\b(up|down|left|right|wait)\b", str(reply).lower())
        return m[0] if m else "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)

