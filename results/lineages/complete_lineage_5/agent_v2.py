import re

ACTIONS = ["up", "down", "left", "right", "wait"]
LEVELS = {
    "level1": {
        "width": 5,
        "height": 5,
        "grid": [
            ".....",
            ".@...",
            "..#..",
            "...$.",
            "....R"
        ],
        "exit": [4, 4],
        "key": [2, 2],
        "door": [2, 4],
        "ember": [],
        "shield_orb": []
    }
}

DOOR_TILES = "#"
KEY_TILES = "$"

class Agent:
    def __init__(self, memory):
        self.memory = memory
        self.key_door_pairs = {}
        self.parse_memory()
        self.grid = None
        self.inventory = []
        self.position = None
        self.target = None
        self.plan = []

    def parse_memory(self):
        for note in self.memory:
            if "open" in note["rule"]:
                match = re.search(r"'(\w)' key opens the (\w) door", note["rule"])
                if match:
                    key = match.group(1)
                    door = match.group(2)
                    self.key_door_pairs[key] = door
            elif "portal" in note["rule"]:
                # Assuming there's only one portal for simplicity
                self.portal = eval(note["evidence_quote"].split(" ")[-1].strip("."))

    def act(self, obs):
        self.grid = obs["grid"]
        self.inventory = obs["inventory"]
        self.feedback = obs.get("feedback", "")
        
        if self.feedback == "You found a key.":
            self.key = eval(self.feedback.split(" ")[-1])
            self.target = self.key
        elif self.feedback == "You found a shield orb.":
            self.shield_orb = eval(self.feedback.split(" ")[-1])
            self.inventory.append("shield_orb")
        elif self.feedback == "You found a portal.":
            self.portal = eval(self.feedback.split(" ")[-1])
            self.target = self.portal
        
        if not self.target:
            self.choose_target()
        
        if not self.plan:
            self.plan = self.breadth_first_search(self.position, self.target)
        
        if not self.plan:
            return "wait"
        
        move = self.plan.pop(0)
        if move == "up":
            return "up"
        elif move == "down":
            return "down"
        elif move == "left":
            return "left"
        elif move == "right":
            return "right"
    
    def choose_target(self):
        if "key" in self.inventory:
            if self.door_position() is not None:
                self.target = self.door_position()
            else:
                self.target = self.exit_position()
        else:
            if self.key_position() is not None:
                self.target = self.key_position()
            elif self.door_position() is not None:
                self.target = self.door_position()
            else:
                self.target = self.exit_position()
    
    def key_position(self):
        for y, row in enumerate(self.grid.split("\n")):
            for x, cell in enumerate(row):
                if cell == KEY_TILES:
                    return [y, x]
        return None
    
    def door_position(self):
        for y, row in enumerate(self.grid.split("\n")):
            for x, cell in enumerate(row):
                if cell == DOOR_TILES:
                    return [y, x]
        return None
    
    def exit_position(self):
        for y, row in enumerate(self.grid.split("\n")):
            for x, cell in enumerate(row):
                if cell == ".":
                    return [y, x]
        return None
    
    def breadth_first_search(self, start, goal):
        queue = [(start, [])]
        visited = set()
        
        while queue:
            (current, path) = queue.pop(0)
            
            if current == goal:
                return path + [goal]
            
            if tuple(current) not in visited:
                visited.add(tuple(current))
                
                for move in ACTIONS[:4]:
                    new_pos = self.move(current, move)
                    if new_pos and new_pos not in visited:
                        queue.append((new_pos, path + [move]))
        
        return []
    
    def move(self, pos, direction):
        y, x = pos
        if direction == "up":
            y -= 1
        elif direction == "down":
            y += 1
        elif direction == "left":
            x -= 1
        elif direction == "right":
            x += 1
        
        if 0 <= y < len(self.grid.split("\n")) and 0 <= x < len(self.grid.split("\n")[0]):
            return [y, x]
        return None

def create_agent(memory):
    return Agent(memory)
