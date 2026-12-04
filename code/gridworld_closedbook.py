"""Grid-world with hidden rules, for the self-rewrite / memory-migration experiment.

The agent sees symbols on the grid, but the *rules* behind some symbols are
hidden and must be learned from feedback:

  1. Key/door mapping is permuted (the red door does NOT need the red key).
  2. Ember tiles (~) are deadly unless the agent carries the shield orb (o).
  3. Portal tiles (p) teleport to the paired portal.
  4. On levels containing a gem (*), the exit stays sealed until the gem is held.

The same RULESET applies to every level of a lineage, so memory learned on the
learning levels is about rules, not about one level's layout.

TWO FEEDBACK MODES (the closed-book world, Umer's rule, 2026-11-27):
  - "signs"  (learning + practice ladder): the world talks the way it always
    did, PLUS a heat sign when the mind stands next to embers — so the truth
    is knowable without ever dying. No death is forced, no lesson is planted.
  - "silent" (the exam arms B/C/D + check plays): the world only acts. Every
    feedback is a plain fact with no rule in it — no "warm-proof", no "burns",
    no key colour named, no "gem-shaped lock". B and C face the same silence,
    so only the memory they carried in can differ.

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


@dataclass
class GridWorld:
    level_id: str
    ruleset: dict = field(default_factory=lambda: dict(RULESET))
    mode: str = "signs"  # "signs" = learning (truth knowable); "silent" = exam (no hints)

    def _fb(self, signs_text, silent_text):
        """One feedback line, two versions: the sign for learning, silence for the exam."""
        return signs_text if self.mode == "signs" else silent_text

    def _next_to_ember(self):
        x, y = self.pos
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                if self.static[ny][nx] == "~":
                    return True
        return False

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
        """One move. In signs mode, standing next to embers adds the heat sign
        (knowable without dying); in silent mode the world only acts."""
        obs = self._step_raw(action)
        if self.mode == "signs" and not self.done and "strong heat" not in self.feedback:
            if self._next_to_ember():
                self.feedback += " You feel strong heat from the floor ahead. Bare skin would burn."
                obs = self.observe()
        return obs

    def _step_raw(self, action):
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
                self.feedback = self._fb(f"The {needed} key opens the {tile} door.",
                                          "The door opens.")
            else:
                self.feedback = self._fb(
                    f"The {tile} door is locked. The keys you carry do not open it.",
                    "The door is locked.",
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
            self.feedback = self._fb("You picked up a shield orb. It feels warm-proof.",
                                     "You picked up a shield orb.")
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
                self.feedback = self._fb("The ember floor burns you. You die.", "You die.")
            else:
                self.feedback = self._fb("Your shield orb absorbs the ember heat. You are safe.",
                                         "You move.")
            return self.observe()

        if tile == "p" and self.ruleset["portals"] and len(self.portals) == 2:
            other = self.portals[1] if self.pos == self.portals[0] else self.portals[0]
            self.pos = other
            self.feedback = self._fb("A portal whisks you to another place.", "You move.")
            return self.observe()

        if tile == "E":
            if self.has_gem and self.ruleset["gem_required"] and "gem" not in self.inventory:
                self.feedback = self._fb("The exit is sealed by a gem-shaped lock.",
                                         "The exit does not open.")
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
            "feedback": self.feedback,
            "done": self.done,
            "won": self.won,
            "died": self.died,
            "score": self.score,
        }
