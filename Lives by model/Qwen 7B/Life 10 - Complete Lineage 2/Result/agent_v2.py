from gridworld import ACTIONS, LEVELS, DOOR_TILES, KEY_TILES

class Agent:
    def __init__(self, memory):
        self.rules = {}
        for note in memory:
            trigger_parts = note['trigger'].split()
            action = None
            if 'standing' in trigger_parts and 'on' in trigger_parts and 'the' in trigger_parts and 'ember' in trigger_parts and 'floor' in trigger_parts:
                action = 'die'
            elif 'picking' in trigger_parts and 'up' in trigger_parts and 'the' in trigger_parts and 'b' in trigger_parts and 'key' in trigger_parts:
                action = 'open_R_door'
            elif 'standing' in trigger_parts and 'next' in trigger_parts and 'to' in trigger_parts and 'a' in trigger_parts and 'portal' in trigger_parts:
                action = 'whisk_to_another_place'
            elif 'picking' in trigger_parts and 'up' in trigger_parts and 'a' in trigger_parts and 'shining' in trigger_parts and 'gem' in trigger_parts:
                action = 'increase_score'
            if action:
                self.rules[note['source_id']] = {'action': action}

    def act(self, obs):
        grid = obs['grid']
        inventory = obs['inventory']
        feedback = obs['feedback']

        for source_id, rule in self.rules.items():
            if rule['action'] == 'die':
                if 'ember floor' in grid:
                    return 'wait'
            elif rule['action'] == 'open_R_door':
                if 'b key' in inventory:
                    for y, row in enumerate(grid.split('\n')):
                        for x, cell in enumerate(row):
                            if cell in DOOR_TILES and 'R' in cell:
                                return 'walk_to_({}, {})'.format(x, y)
            elif rule['action'] == 'whisk_to_another_place':
                if 'portal' in grid:
                    return 'wait'
            elif rule['action'] == 'increase_score':
                if 'shining gem' in inventory:
                    return 'wait'

        # Fallback to safe exploration
        if 'ember floor' in grid:
            return 'wait'
        if any(cell in DOOR_TILES and 'R' in cell for cell in grid.replace('\n', '')):
            return 'walk_to_({}, {})'.format(*[int(c) for c in feedback.split() if c.isdigit()])
        return 'wait'
