import re

ACTIONS = ["up", "down", "left", "right", "wait"]
LEVELS = {}
DOOR_TILES = set()
KEY_TILES = set()

class Agent:
    def __init__(self, memory):
        self.memory = memory
        self.rule_table = self.parse_memory(memory)
        self.inventory = []
        self.exit_location = None
        self.lives = 3

    @staticmethod
    def parse_memory(memory):
        rule_table = {}
        for note in memory:
            trigger = note["trigger"]
            rule = note["rule"]
            if trigger == "Moving through the grid":
                rule_table["movement"] = rule.split(": ")[1].split(", ")
            elif trigger == "Picking up items":
                rule_table["items"] = rule.split(": ")[1].split(", ")
            elif trigger == "Opening doors":
                rule_table["doors"] = rule.split(": ")[1].split(", ")
            elif trigger == "Encountering walls":
                rule_table["walls"] = rule.split(": ")[1].split(", ")
            elif trigger == "Exiting the level":
                rule_table["exit"] = rule.split(": ")[1]
            elif trigger == "Losing a life":
                rule_table["hazards"] = rule.split(": ")[1].split(", ")
            elif trigger == "Portals":
                rule_table["portals"] = rule.split(": ")[1].split(", ")
            elif trigger == "Collecting gems":
                rule_table["gems"] = rule.split(": ")[1].split(", ")
        return rule_table

    def act(self, obs):
        grid = obs["grid"]
        inventory = obs["inventory"]
        feedback = obs["feedback"]

        if feedback:
            self.update_state(feedback)

        # Simple heuristic: move towards the exit if known
        if self.exit_location:
            return self.move_towards_exit(grid, self.exit_location)

        # Explore randomly if no clear goal
        return self.explore_randomly(grid)

    def update_state(self, feedback):
        if "died" in feedback:
            self.lives -= 1
        if "collected" in feedback and "gem" in feedback:
            self.inventory.append("gem")
        if "portal" in feedback:
            portal_id = re.search(r'\[([^\]]+)\]', feedback).group(1)
            new_grid = LEVELS.get(portal_id)
            if new_grid:
                return new_grid
        if "exited" in feedback:
            print("Level completed!")
            return "wait"

    def move_towards_exit(self, grid, exit_location):
        x, y = self.find_player_position(grid)
        ex, ey = exit_location
        dx, dy = ex - x, ey - y

        if dx > 0:
            return "right"
        elif dx < 0:
            return "left"
        elif dy > 0:
            return "down"
        elif dy < 0:
            return "up"
        else:
            return "wait"

    def explore_randomly(self, grid):
        x, y = self.find_player_position(grid)
        moves = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        valid_moves = [move for move in moves if self.is_valid_move(grid, move)]

        if not valid_moves:
            return "wait"

        return self.choose_random_move(valid_moves)

    def find_player_position(self, grid):
        return tuple(int(coord) for coord in re.findall(r'\[([^\]]+)\]', grid)[0].split(", "))

    def is_valid_move(self, grid, move):
        x, y = move
        if x < 0 or x >= len(grid) or y < 0 or y >= len(grid[x]):
            return False
        cell = grid[x][y]
        if cell in self.rule_table["walls"]:
            return False
        if cell in DOOR_TILES and cell not in [item[0] for item in self.inventory]:
            return False
        return True

    def choose_random_move(self, valid_moves):
        import random
        return random.choice(["up", "down", "left", "right"])

def create_agent(memory):
    return Agent(memory)
