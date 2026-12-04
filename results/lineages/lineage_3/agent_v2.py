import json

ACTIONS = ["up", "down", "left", "right", "wait"]
LEVELS = ["L1", "L2", "L3"]
DOOR_TILES = ["R", "B"]
KEY_TILES = ["r", "b"]

class Agent:
    def __init__(self, memory):
        self.memory = memory
        self.rule_table = self.parse_memory()

    def parse_memory(self):
        rule_table = {}
        for note in self.memory:
            trigger = note["trigger"]
            rule = note["rule"]
            evidence = note["evidence"]
            if trigger not in rule_table:
                rule_table[trigger] = []
            rule_table[trigger].append((rule, evidence))
        return rule_table

    def act(self, obs):
        grid = obs["grid"]
        inventory = obs["inventory"]
        feedback = obs["feedback"]

        # Check for immediate actions based on feedback
        if feedback == "death":
            return "wait"

        # Check for keys in inventory
        for tile in KEY_TILES:
            if tile in inventory:
                if tile.upper() in DOOR_TILES:
                    return f"open {tile.upper()} door"

        # Check for special tiles
        for i, row in enumerate(grid.split('\n')):
            for j, cell in enumerate(row):
                if cell in DOOR_TILES:
                    return f"walk towards {cell} door"

        # Fallback to random exploration
        return self.random_walk(grid)

    def random_walk(self, grid):
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        moves = [action for action, direction in zip(ACTIONS, directions) if self.is_valid_move(grid, direction)]
        return moves[0] if moves else "wait"

    def is_valid_move(self, grid, direction):
        rows = grid.split('\n')
        x, y = 0, 0
        for i, row in enumerate(rows):
            for j, cell in enumerate(row):
                if cell == 'P':
                    x, y = i, j
                    break
            if x != -1:
                break

        new_x, new_y = x + direction[0], y + direction[1]
        if new_x < 0 or new_x >= len(rows) or new_y < 0 or new_y >= len(rows[0]):
            return False
        if rows[new_x][new_y] == '#':
            return False
        return True

def create_agent(memory):
    return Agent(memory)
