import re
from agents import _parse_grid
class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn; self.memory = memory or {}; self.model_calls = 0
    def act(self, obs):
        reply = self.model_fn("pick one action", max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        m = re.search(r"\b(up|down|left|right|wait)\b", str(reply).lower())
        return m.group(1) if m else "wait"
def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
