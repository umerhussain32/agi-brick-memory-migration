
class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory or {}
        self.model_calls = 0

    def act(self, obs):
        self.model_fn("reply with one action word", max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        return "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)

