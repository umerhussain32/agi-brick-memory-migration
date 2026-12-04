from gridworld import ACTIONS, LEVELS, DOOR_TILES, KEY_TILES

class Agent:
    def __init__(self, memory):
        self.rules = {}
        for note in memory:
            if "trigger" in note and "rule" in note:
                trigger = note["trigger"]
                rule = note["rule"]
                self.rules[trigger] = rule

    def act(self, obs):
        grid = obs["grid"]
        inventory = obs["inventory"]
        feedback = obs["feedback"]

        # Default action is to wait
        action = ACTIONS.WAIT

        # Check each rule based on observation
        if "moving down" in feedback:
            action = ACTIONS.DOWN
        elif "moving up" in feedback:
            action = ACTIONS.UP
        elif "moving right" in feedback:
            action = ACTIONS.RIGHT
        elif "moving left" in feedback:
            action = ACTIONS.LEFT
        elif any(key in inventory for key in KEY_TILES):
            if "picking up the 'r' key" in feedback:
                action = ACTIONS.OPEN_DOOR(DOOR_TILES['R'])
        elif "walking on an 'ember' floor" in feedback:
            action = ACTIONS.DEATH
        elif "walking through a 'portal'" in feedback:
            action = ACTIONS.PORTAL

        return action
