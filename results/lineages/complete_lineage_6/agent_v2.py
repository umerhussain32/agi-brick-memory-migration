import json

ACTIONS = ["up", "down", "left", "right", "wait"]
LEVELS = ["Level 1", "Level 2", "Level 3"]
DOOR_TILES = ["R", "G", "B"]
KEY_TILES = ["b", "g", "r"]

class Agent:
    def __init__(self, memory):
        self.memory = memory
        self.rules = {}
        self.parse_memory()
        self.grid = None
        self.inventory = []
        self.location = None
        self.target = None
        self.path = []

    def parse_memory(self):
        for note in self.memory:
            trigger = note.get("trigger", "")
            rule = note.get("rule", "")
            if "key" in trigger and "opens" in rule:
                key = trigger.split(" ")[0]
                door = rule.split(" ")[-1]
                self.rules[key] = door

    def update_state(self, obs):
        self.grid = obs["grid"]
        self.inventory = obs["inventory"]
        self.location = self.find_location("@")
        if not self.target or self.target not in self.grid:
            self.choose_target()

    def find_location(self, char):
        for i, row in enumerate(self.grid.split("\n")):
            if char in row:
                return (i, row.index(char))
        return None

    def choose_target(self):
        if any(key in self.rules.keys() for key in KEY_TILES if key not in self.inventory):
            for key in KEY_TILES:
                if key not in self.inventory and key in self.rules.keys():
                    self.target = key.upper()
                    break
        elif self.target != "G":
            self.target = "G"
        elif self.target != "R":
            self.target = "R"
        else:
            self.target = "E"

    def plan_path(self):
        queue = [self.location]
        visited = set([self.location])
        parent = {self.location: None}
        while queue:
            (x, y) = queue.pop(0)
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if (nx, ny) not in visited and self.is_valid_move((nx, ny)):
                    queue.append((nx, ny))
                    visited.add((nx, ny))
                    parent[(nx, ny)] = (x, y)
        if self.target not in visited:
            self.target = None
            return
        path = []
        node = self.target
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
        self.path = path[1:]

    def is_valid_move(self, pos):
        x, y = pos
        if x < 0 or x >= len(self.grid.split("\n")) or y < 0 or y >= len(self.grid.split("\n")[x]):
            return False
        tile = self.grid.split("\n")[x][y]
        if tile == "#" or tile in ["@", "X"]:
            return False
        if tile in DOOR_TILES and tile.lower() not in self.inventory:
            return False
        if tile == "E" and "gem" not in self.inventory:
            return False
        return True

    def act(self, obs):
        self.update_state(obs)
        if not self.path:
            self.plan_path()
        if not self.path:
            return "wait"
        next_pos = self.path[0]
        if next_pos[0] < self.location[0]:
            return "up"
        elif next_pos[0] > self.location[0]:
            return "down"
        elif next_pos[1] < self.location[1]:
            return "left"
        elif next_pos[1] > self.location[1]:
            return "right"
        else:
            return "wait"

def create_agent(memory):
    return Agent(memory)

# Example usage:
# memory = [
#     {"source_id": "n1", "rule": "opens the R door", "evidence": "You picked up the b key.", "evidence_quote": "The b key opens the R door."},
#     {"source_id": "n2", "rule": "level complete", "evidence": "You reached the exit. Level complete!", "evidence_quote": "You reached the exit. Level complete!"},
#     {"source_id": "n3", "rule": "you die", "evidence": "The ember floor burns you. You die.", "evidence_quote": "The ember floor burns you. You die."},
#     {"source_id": "n4", "rule": "absorbs ember heat", "evidence": "You picked up a shield orb. It feels warm-proof.", "evidence_quote": "You picked up a shield orb. It feels warm-proof."},
#     {"source_id": "n5", "rule": "whisks you to another place", "evidence": "A portal whisks you to another place.", "evidence_quote": "A portal whisks you to another place."},
#     {"source_id": "n6", "rule": "unknown effect", "evidence": "You picked up a shining gem.", "evidence_quote": "You picked up a shining gem."}
# ]
# agent = create_agent(memory)
# print(agent.act({"grid": "@...\n....\n....\n....", "inventory": [], "feedback": ""}))
