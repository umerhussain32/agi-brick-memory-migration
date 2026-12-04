import re

ACTIONS = ["up", "down", "left", "right", "wait"]
LEVELS = {}
DOOR_TILES = {}
KEY_TILES = {}

def create_agent(memory):
    class Agent:
        def __init__(self):
            self.rule_table = self.parse_memory(memory)
            self.inventory = []
            self.position = None
            self.exit_position = None

        def parse_memory(self, memory):
            rule_table = {}
            for note in memory:
                trigger = note["trigger"].split(" ")[-1]
                action = trigger.replace("ing", "")
                if action not in ACTIONS:
                    continue
                rule = note["rule"]
                evidence = note["evidence"]
                pattern = re.compile(rf"{action} -> (.+)")
                matches = pattern.findall(evidence)
                rule_table[action] = matches[0] if matches else None
            return rule_table

        def act(self, obs):
            grid = obs["grid"]
            inventory = obs["inventory"]
            feedback = obs["feedback"]

            # Update position and inventory
            self.update_state(grid, inventory)

            # Check for win condition
            if self.check_win_condition(feedback):
                return "wait"

            # Check for death condition
            if self.check_death_condition(feedback):
                return "wait"

            # Parse feedback to update rule table
            self.update_rule_table(feedback)

            # Plan next action
            action = self.plan_action()
            return action

        def update_state(self, grid, inventory):
            # Placeholder for updating position and inventory
            pass

        def check_win_condition(self, feedback):
            return "Level complete!" in feedback

        def check_death_condition(self, feedback):
            return "You die" in feedback

        def update_rule_table(self, feedback):
            for action, rule in self.rule_table.items():
                if action in feedback:
                    self.rule_table[action] = rule + "\n" + feedback

        def plan_action(self):
            for action, rule in self.rule_table.items():
                if "You move." in rule or "You pick up" in rule or "The portal" in rule:
                    return action
            return "wait"

    return Agent()
