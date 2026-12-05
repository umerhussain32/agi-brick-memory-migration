from gridworld import ACTIONS, LEVELS, DOOR_TILES, KEY_TILES

class Agent:
    def __init__(self, memory):
        self.memory = memory
        self.rules = {}
        self.parse_memory()

    def parse_memory(self):
        for note in self.memory:
            trigger = note["trigger"]
            rule = note["rule"]
            evidence = note["evidence"]
            if trigger not in self.rules:
                self.rules[trigger] = []
            self.rules[trigger].append((rule, evidence))

    def act(self, obs):
        grid = obs["grid"]
        inventory = obs["inventory"]
        feedback = obs["feedback"]

        # Fallback to safe exploration if no specific rules apply
        action = self.explore_safely(grid, inventory)

        return action

    def explore_safely(self, grid, inventory):
        # Simple heuristic to find an adjacent empty cell
        x, y = self.find_start_position(grid)
        directions = [ACTIONS.UP, ACTIONS.DOWN, ACTIONS.LEFT, ACTIONS.RIGHT]
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            nx, ny = x + dx, y + dy
            new_pos = f"{nx},{ny}"
            if new_pos in grid and grid[new_pos] != '#':
                return new_pos.split(',')[0], new_pos.split(',')[1]

        return "wait"

    def find_start_position(self, grid):
        for key, value in grid.items():
            if value == '@':
                return int(key.split(',')[0]), int(key.split(',')[1])
        return 0, 0

def create_agent(memory):
    return Agent(memory)
