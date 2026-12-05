"""Grid-world with hidden rules, for the self-rewrite / memory-migration experiment.

The agent sees symbols on the grid, but the *rules* behind some symbols are
hidden and must be learned from feedback:

  1. Key/door mapping is permuted (the red door does NOT need the red key).
  2. Ember tiles (~) are deadly unless the agent carries the shield orb (o).
  3. Portal tiles (p) teleport to the paired portal.
  4. On levels containing a gem (*), the exit stays sealed until the gem is held.

The same RULESET applies to every level of a lineage, so memory learned on the
learning levels is about rules, not about one level's layout.

Symbols: # wall, . floor, S start, E exit, r/b/g keys, R/B/G doors,
         o shield orb, * gem, ~ ember, p portal.
Actions: up, down, left, right, wait.
"""

from dataclasses import dataclass, field

# The experiment's hidden ruleset. The agent is never told this.
RULESET = {
    "keydoor": {"R": "b", "B": "r", "G": "g"},  # door colour -> key colour needed
    "ember_deadly": True,   # ~ kills unless the shield orb is carried
    "gem_required": True,   # exit sealed until gem held (on levels with a gem)
    "portals": True,
}

# What an agent with EMPTY memory typically assumes (used by the demo agent).
NAIVE_RULES = {
    "keydoor": {"R": "r", "B": "b", "G": "g"},
    "ember_deadly": False,
    "gem_required": False,
    "portals": True,
}

LEVELS = {
    # One permuted door (R needs b); r is a decoy.
    "L1": [
        "###########",
        "#S..#....E#",
        "#.b.#.....#",
        "#.r.R.....#",
        "#...#.....#",
        "###########",
    ],
    # Ember band is the only way down; the shield orb is upstairs.
    "L2": [
        "###########",
        "#S..o.....#",
        "#.........#",
        "#~~~~~~~~~#",
        "#.........#",
        "#....E....#",
        "###########",
    ],
    # Portal is the only way down; exit is gem-sealed.
    "L3": [
        "###########",
        "#S..p.....#",
        "###########",
        "#.........#",
        "#..*....E.#",
        "#....p....#",
        "###########",
    ],
    # Permuted door (B needs r), then orb, then an ember band.
    "L4": [
        "############",
        "#S..r#.....#",
        "#..b.B..o..#",
        "#....#.....#",
        "#~~~~~~~~~~#",
        "#..........#",
        "#.....E....#",
        "############",
    ],
    # Green door really does take the green key; exit is gem-sealed.
    "L5": [
        "############",
        "#S..g#.....#",
        "#....#..*..#",
        "#....G.....#",
        "#....#.....#",
        "#..~~#..E..#",
        "#..~~#.....#",
        "############",
    ],
    # Everything combined: permuted door, orb, ember band, gem-sealed exit.
    "L6": [
        "############",
        "#S.r#......#",
        "#.b.R......#",
        "#...#...o..#",
        "#~~~~~~~~~~#",
        "#..........#",
        "#..*....E..#",
        "############",
    ],
}

LEARNING_LEVELS = ["L1", "L2", "L3"]
EVAL_LEVELS = ["L1", "L2", "L3", "L4", "L5", "L6"]

ACTIONS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0), "wait": (0, 0)}
KEY_TILES = {"r", "b", "g"}
DOOR_TILES = {"R", "B", "G"}



# ================= WORLD 2 (CLOSED-BOOK) FEEDBACK REGIME =================
# "teaching": full feedback, plus honest signs (heat near embers, the
# gem-lock on a sealed exit) so every rule CAN be learned without dying.
# "silent": the exam regime - the world acts but does not teach. Pickups
# are unnamed, a shielded ember step is a plain move, death gives no
# reason. Identical for every arm; only the memory a player carries in
# can differ. Nothing is ever forced: death stays possible, never scripted.
FEEDBACK_MODE = "teaching"


def set_feedback_mode(mode):
    global FEEDBACK_MODE
    assert mode in ("teaching", "silent")
    FEEDBACK_MODE = mode


def _silence(fb):
    if fb.startswith("The ") and " key opens the " in fb:
        return "Something opens."
    if fb.startswith("The ") and " door is locked" in fb:
        return "It will not open."
    if fb.startswith("You picked up the "):
        return "You picked up something."
    if fb in ("You picked up a shield orb. It feels warm-proof.",
              "You picked up a shining gem."):
        return "You picked up something."
    if fb == "The ember floor burns you. You die.":
        return "The play ends."
    if fb == "Your shield orb absorbs the ember heat. You are safe.":
        return "You move."
    if fb == "A portal whisks you to another place.":
        return "You move."
    if fb == "The exit is sealed by a gem-shaped lock.":
        return "It will not open."
    if fb == "You reached the exit. Level complete!":
        return "Level complete."
    return fb


def _feedback_out(world):
    fb = world.feedback
    if FEEDBACK_MODE == "silent":
        return _silence(fb)
    if not world.done:
        x, y = world.pos
        tiles = set()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < world.width and 0 <= ny < world.height:
                tiles.add(world._tile(nx, ny))
        if "~" in tiles and world._tile(x, y) != "~":
            fb += " You feel strong heat nearby. Bare skin would burn."
        if ("E" in tiles and world.has_gem and world.ruleset["gem_required"]
                and "gem" not in world.inventory):
            fb += " A gem-shaped lock glows on the exit."
    return fb


@dataclass
class GridWorld:
    level_id: str
    ruleset: dict = field(default_factory=lambda: dict(RULESET))

    def __post_init__(self):
        rows = LEVELS[self.level_id]
        self.height = len(rows)
        self.width = len(rows[0])
        self.static = [list(r) for r in rows]
        self.start = None
        self.portals = []
        self.has_gem = False
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == "S":
                    self.start = (x, y)
                elif ch == "p":
                    self.portals.append((x, y))
                elif ch == "*":
                    self.has_gem = True
        self.reset()

    def reset(self):
        self.pos = self.start
        self.inventory = set()       # key colours, 'orb', 'gem'
        self.opened = set()          # door positions already opened
        self.collected = set()       # item positions already picked up
        self.steps = 0
        self.score = 0
        self.done = False
        self.won = False
        self.died = False
        self.feedback = "You are at the start. Find the exit (E)."
        return self.observe()

    # ---- internals -----------------------------------------------------
    def _tile(self, x, y):
        if (x, y) in self.collected:
            return "."
        if (x, y) in self.opened:
            return "."
        return self.static[y][x]

    def _passable(self, x, y):
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        return self._tile(x, y) != "#"

    # ---- main API ------------------------------------------------------
    def step(self, action):
        if self.done:
            return self.observe()
        if action not in ACTIONS:
            self.feedback = f"Invalid action '{action}'. Use up/down/left/right/wait."
            return self.observe()
        self.steps += 1
        self.score -= 1
        dx, dy = ACTIONS[action]
        nx, ny = self.pos[0] + dx, self.pos[1] + dy
        tile = self._tile(nx, ny) if self._passable(nx, ny) else "#"

        if tile == "#":
            self.feedback = "A wall blocks you."
            return self.observe()

        if tile in DOOR_TILES:
            needed = self.ruleset["keydoor"][tile]
            if needed in self.inventory:
                self.opened.add((nx, ny))
                self.pos = (nx, ny)
                self.feedback = f"The {needed} key opens the {tile} door."
            else:
                self.feedback = (
                    f"The {tile} door is locked. The keys you carry do not open it."
                )
            return self.observe()

        self.pos = (nx, ny)

        if tile in KEY_TILES and (nx, ny) not in self.collected:
            self.collected.add((nx, ny))
            self.inventory.add(tile)
            self.score += 5
            self.feedback = f"You picked up the {tile} key."
            return self.observe()

        if tile == "o" and (nx, ny) not in self.collected:
            self.collected.add((nx, ny))
            self.inventory.add("orb")
            self.score += 5
            self.feedback = "You picked up a shield orb. It feels warm-proof."
            return self.observe()

        if tile == "*" and (nx, ny) not in self.collected:
            self.collected.add((nx, ny))
            self.inventory.add("gem")
            self.score += 5
            self.feedback = "You picked up a shining gem."
            return self.observe()

        if tile == "~":
            if self.ruleset["ember_deadly"] and "orb" not in self.inventory:
                self.died = True
                self.done = True
                self.score -= 50
                self.feedback = "The ember floor burns you. You die."
            else:
                self.feedback = "Your shield orb absorbs the ember heat. You are safe."
            return self.observe()

        if tile == "p" and self.ruleset["portals"] and len(self.portals) == 2:
            other = self.portals[1] if self.pos == self.portals[0] else self.portals[0]
            self.pos = other
            self.feedback = "A portal whisks you to another place."
            return self.observe()

        if tile == "E":
            if self.has_gem and self.ruleset["gem_required"] and "gem" not in self.inventory:
                self.feedback = "The exit is sealed by a gem-shaped lock."
            else:
                self.won = True
                self.done = True
                self.score += 100
                self.feedback = "You reached the exit. Level complete!"
            return self.observe()

        self.feedback = "You move."
        return self.observe()

    def observe(self):
        grid = []
        for y in range(self.height):
            row = ""
            for x in range(self.width):
                if (x, y) == self.pos:
                    row += "@"
                else:
                    row += self._tile(x, y)
            grid.append(row)
        return {
            "level": self.level_id,
            "grid": "\n".join(grid),
            "inventory": sorted(self.inventory),
            "steps": self.steps,
            "feedback": _feedback_out(self),
            "done": self.done,
            "won": self.won,
            "died": self.died,
            "score": self.score,
        }
