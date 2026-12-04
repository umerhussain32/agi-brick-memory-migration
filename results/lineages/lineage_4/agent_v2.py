from gridworld import ACTIONS, LEVELS, DOOR_TILES, KEY_TILES

class Agent:
    def __init__(self, memory):
        self.memory = memory
        self.rule_table = {}
        self.parse_memory()

    def parse_memory(self):
        for note in self.memory:
            trigger = note["trigger"]
            rule = note["rule"]
            if trigger not in self.rule_table:
                self.rule_table[trigger] = rule

    def act(self, obs):
        grid = obs["grid"]
        inventory = obs["inventory"]
        feedback = obs["feedback"]

        # Check for immediate actions based on feedback
        if "win" in feedback:
            return "wait"
        elif "lose" in feedback:
            return "wait"

        # Check for specific triggers in the grid
        for y, row in enumerate(grid.split('\n')):
            for x, cell in enumerate(row):
                if cell == "P":
                    px, py = x, y
                if cell in DOOR_TILES:
                    dx, dy = x, y
                if cell in KEY_TILES:
                    kx, ky = x, y

        # Determine next action based on rules
        possible_actions = []
        if (px + 1 < len(grid.split('\n')[py]) and grid.split('\n')[py][px + 1] != '#'):
            possible_actions.append("right")
        if (px > 0 and grid.split('\n')[py][px - 1] != '#'):
            possible_actions.append("left")
        if (py + 1 < len(grid.split('\n')) and grid.split('\n')[py + 1][px] != '#'):
            possible_actions.append("down")
        if (py > 0 and grid.split('\n')[py - 1][px] != '#'):
            possible_actions.append("up")

        if "right" in possible_actions and "right" in self.rule_table.values():
            return "right"
        if "left" in possible_actions and "left" in self.rule_table.values():
            return "left"
        if "down" in possible_actions and "down" in self.rule_table.values():
            return "down"
        if "up" in possible_actions and "up" in self.rule_table.values():
            return "up"

        # Fallback to safe exploration
        return "wait"

def create_agent(memory):
    return Agent(memory)
