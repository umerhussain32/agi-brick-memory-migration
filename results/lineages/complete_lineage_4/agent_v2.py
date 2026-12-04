from gridworld import ACTIONS, LEVELS, DOOR_TILES, KEY_TILES

def create_agent(memory):
    class Agent:
        def __init__(self):
            self.memory = {note['source_id']: note for note in memory}
            self.inventory = []
            self.position = None
            self.grid_size = None

        def act(self, obs):
            if self.position is None:
                self.position = tuple(int(coord) for coord in obs['grid'].split()[0].split(','))
                self.grid_size = int(obs['grid'].split()[1])

            for tile_type in [DOOR_TILES, KEY_TILES]:
                if tile_type in obs['grid']:
                    return self.handle_tile(tile_type, obs)

            if obs['feedback'] == 'You found the exit!':
                return 'wait'

            return 'random_move'

        def handle_tile(self, tile_type, obs):
            if tile_type == DOOR_TILES:
                for door_char in DOOR_TILES:
                    if door_char in obs['grid']:
                        door_pos = self.find_position(door_char, obs)
                        if door_pos:
                            key_char = self.get_key_for_door(door_char)
                            if key_char in self.inventory:
                                return self.move_to(door_pos)
                            else:
                                return 'wait'
            elif tile_type == KEY_TILES:
                for key_char in KEY_TILES:
                    if key_char in obs['grid']:
                        key_pos = self.find_position(key_char, obs)
                        if key_pos:
                            return self.move_to(key_pos)

            return 'wait'

        def find_position(self, char, obs):
            grid_str = obs['grid']
            rows = grid_str.split('\n')
            for i, row in enumerate(rows):
                if char in row:
                    col = row.index(char)
                    return (i, col)
            return None

        def get_key_for_door(self, door_char):
            for note in self.memory.values():
                if note['rule'].startswith('use the key'):
                    parts = note['rule'].split()
                    if parts[5] == door_char:
                        return parts[3]
            return None

        def move_to(self, pos):
            x_diff = pos[0] - self.position[0]
            y_diff = pos[1] - self.position[1]

            if x_diff > 0:
                return 'down'
            elif x_diff < 0:
                return 'up'
            elif y_diff > 0:
                return 'right'
            elif y_diff < 0:
                return 'left'

            return 'wait'

        def random_move(self):
            actions = ['up', 'down', 'left', 'right', 'wait']
            return actions[actions.index(self.last_action) + 1] if hasattr(self, 'last_action') else 'random_move'

    return Agent()
