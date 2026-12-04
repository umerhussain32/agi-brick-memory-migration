import re

ACTIONS = ["up", "down", "left", "right", "wait"]
LEVELS = []
DOOR_TILES = set()
KEY_TILES = set()

class Agent:
    def __init__(self, memory):
        self.memory_table = {}
        self.parse_memory(memory)
    
    def parse_memory(self, memory):
        for note in memory:
            trigger = note["trigger"].lower()
            rule = note["rule"].lower()
            evidence = note["evidence"].lower()
            
            # Extract relevant information from evidence
            if "level" in trigger:
                level_match = re.search(r"in level (\w+)", evidence)
                if level_match:
                    level = level_match.group(1)
                    if level not in self.memory_table:
                        self.memory_table[level] = {}
                    
                    if trigger in self.memory_table[level]:
                        self.memory_table[level][trigger].append((rule, evidence))
                    else:
                        self.memory_table[level][trigger] = [(rule, evidence)]
    
    def act(self, obs):
        grid = obs["grid"].split("\n")
        inventory = obs["inventory"]
        feedback = obs.get("feedback", "").lower()
        
        # Check if there's any direct action to take based on current state
        for level, triggers in self.memory_table.items():
            for trigger, rules_evidences in triggers.items():
                for rule, evidence in rules_evidences:
                    if trigger in feedback or trigger in grid:
                        if rule == "teleports to another location in the world":
                            return "wait"  # Placeholder, actual logic needed
                        elif rule == "opens the 'r' door":
                            if "key" in inventory:
                                return "wait"  # Placeholder, actual logic needed
                        elif rule == "causes death if stepped on":
                            if "ember floor" in grid:
                                return "wait"  # Placeholder, actual logic needed
        
        # Fallback to safe exploration
        return self.explore_safely(grid)
    
    def explore_safely(self, grid):
        directions = [("up", -1, 0), ("down", 1, 0), ("left", 0, -1), ("right", 0, 1)]
        for direction, dx, dy in directions:
            nx, ny = self.find_next_position(grid, dx, dy)
            if nx >= 0 and nx < len(grid) and ny >= 0 and ny < len(grid[0]):
                if grid[nx][ny] != "#":
                    return direction
        return "wait"
    
    def find_next_position(self, grid, dx, dy):
        for i in range(len(grid)):
            for j in range(len(grid[i])):
                if grid[i][j] != "#":
                    return i + dx, j + dy
        return -1, -1

def create_agent(memory):
    return Agent(memory)
