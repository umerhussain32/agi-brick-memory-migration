from gridworld import ACTIONS, LEVELS, DOOR_TILES, KEY_TILES

class Agent:
    def __init__(self, memory):
        self.memory_table = {}
        for note in memory:
            trigger = note["source_id"]
            rule = note["rule"]
            self.memory_table[trigger] = rule

    def act(self, obs):
        grid = obs["grid"]
        inventory = obs["inventory"]
        feedback = obs["feedback"]

        if feedback:
            for key, value in self.memory_table.items():
                if key in feedback.lower():
                    return value

        # Fallback to safe exploration
        possible_actions = [action for action in ACTIONS if action != "wait"]
        return possible_actions[0]

def create_agent(memory):
    return Agent(memory)
