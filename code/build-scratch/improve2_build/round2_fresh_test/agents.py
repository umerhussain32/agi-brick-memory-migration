"""Agents for the grid-world.

Agent interface (V1, and the contract every generated V2 must keep):
    create_agent(memory) -> agent with .act(obs) -> one of
    "up" / "down" / "left" / "right" / "wait"
where `memory` is a list of note dicts:
    {"id": str, "trigger": str, "rule": str, "evidence": str}
and `obs` is the dict returned by GridWorld.observe().

Two reference agents live here:
  * PlannerAgent - a BFS planner driven by an explicit rules dict. With the
    TRUE rules it is the oracle; with NAIVE_RULES it is the "empty memory"
    stand-in used to validate that memory actually matters in this game.
  * LLMAgent - wraps a text-generation callable (the Colab model). It reads
    its memory notes as text and answers with one action per step.
"""

from collections import deque

from gridworld import ACTIONS, DOOR_TILES, KEY_TILES, LEVELS, RULESET

DIRS = ["up", "down", "left", "right"]


def _parse_grid(obs):
    # Accept the whole observation dict OR the grid text alone. The name
    # promises a grid; model-written shells kept passing obs["grid"] and
    # dying here (lineages 10, 11, 12). Both shapes now work; the dict
    # shape is unchanged for V1.
    if isinstance(obs, str):
        obs = {"grid": obs, "level": None}
    rows = obs["grid"].split("\n")
    pos = None
    grid = []
    for y, row in enumerate(rows):
        out = ""
        for x, ch in enumerate(row):
            if ch == "@":
                pos = (x, y)
                out += "."
            else:
                out += ch
        grid.append(out)
    # The '@' hides the tile the agent is standing on. Persistent tiles
    # (exit, ember, portal) still matter for planning, so restore them
    # from the level's static map.
    if pos is not None and obs.get("level") in LEVELS:
        under = LEVELS[obs["level"]][pos[1]][pos[0]]
        if under in "E~p":
            row = grid[pos[1]]
            grid[pos[1]] = row[: pos[0]] + under + row[pos[0] + 1:]
    return grid, pos


class PlannerAgent:
    """BFS planner over (pos, inventory, opened doors, collected items),
    using an assumed ruleset to predict what tiles do."""

    def __init__(self, rules):
        self.rules = rules

    # internal transition: returns (npos, ninv, nopened, ncollected) or None
    def _sim_step(self, grid, portals, has_gem, state, action):
        (x, y), inv, opened, collected = state
        dx, dy = ACTIONS[action]
        nx, ny = x + dx, y + dy
        if not (0 <= ny < len(grid) and 0 <= nx < len(grid[0])):
            return None
        tile = grid[ny][nx]
        if (nx, ny) in collected or (nx, ny) in opened:
            tile = "."
        if tile == "#":
            return None
        inv = set(inv)
        opened = set(opened)
        collected = set(collected)
        if tile in DOOR_TILES:
            if self.rules["keydoor"][tile] not in inv:
                return None
            opened.add((nx, ny))
            return ((nx, ny), frozenset(inv), frozenset(opened), frozenset(collected))
        if tile in KEY_TILES:
            inv.add(tile)
            collected.add((nx, ny))
        elif tile == "o":
            inv.add("orb")
            collected.add((nx, ny))
        elif tile == "*":
            inv.add("gem")
            collected.add((nx, ny))
        elif tile == "~":
            if self.rules["ember_deadly"] and "orb" not in inv:
                return None  # planner avoids death under its assumed rules
        elif tile == "p" and self.rules["portals"] and len(portals) == 2:
            other = portals[1] if (nx, ny) == portals[0] else portals[0]
            return (other, frozenset(inv), frozenset(opened), frozenset(collected))
        return ((nx, ny), frozenset(inv), frozenset(opened), frozenset(collected))

    def _is_goal(self, grid, has_gem, state):
        (x, y), inv, _, _ = state
        if grid[y][x] != "E":
            return False
        if has_gem and self.rules["gem_required"] and "gem" not in inv:
            return False
        return True

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        portals = [(x, y) for y, row in enumerate(grid) for x, ch in enumerate(row) if ch == "p"]
        has_gem = any("*" in row for row in grid)
        start = (pos, frozenset(obs["inventory"]), frozenset(), frozenset())
        if self._is_goal(grid, has_gem, start):
            return "wait"
        seen = {start}
        queue = deque([(start, None)])
        while queue:
            state, first = queue.popleft()
            for action in DIRS:
                nxt = self._sim_step(grid, portals, has_gem, state, action)
                if nxt is None or nxt in seen:
                    continue
                step_first = first if first is not None else action
                if self._is_goal(grid, has_gem, nxt):
                    return step_first
                seen.add(nxt)
                queue.append((nxt, step_first))
        return "wait"  # no plan under assumed rules


def create_agent(memory):
    """V1 reference agent factory: the oracle planner with the true rules.

    In the real experiment the LLM *plays* through LLMAgent; this factory is
    the harness contract demo and the human-written-V2 stand-in (arm D uses a
    separately written V2; see README)."""
    return PlannerAgent(RULESET)


TILE_DESC = {
    "#": "wall", ".": "open floor", "S": "start square", "E": "EXIT",
    "r": "red key", "b": "blue key", "g": "green key",
    "R": "red door (locked)", "B": "blue door (locked)", "G": "green door (locked)",
    "o": "shield orb", "*": "gem", "~": "ember floor", "p": "portal",
}


class LLMAgent:
    """Plays by asking a language model for one action per step.

    model_fn: callable(prompt: str) -> str
    memory: list of note dicts (may be empty)

    V2 observation (changed after pilot round 1, 2026-11-05): round 1's
    bare grid + last-6-actions prompt produced pure up/down oscillation -
    the model never explored, so it gathered evidence for only 1 of the 4
    hidden rules. The agent now also reports its position, the tile in
    each direction with visited/unvisited status, the list of open
    unvisited directions, and its full action->feedback history. The model
    remains the only decision-maker; this is interface, not a planner.
    """

    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory or []
        self.history = []          # [(action, feedback)] pairs
        self.visited = set()       # {(x, y)}
        self._pending = None       # last action, awaiting its feedback

    def _prompt(self, obs):
        grid, pos = _parse_grid(obs)
        x, y = pos
        self.visited.add(pos)
        notes = "\n".join(
            f"- [{n.get('id','?')}] When {n.get('trigger','')}: {n.get('rule','')}"
            for n in self.memory
        ) or "(no memory notes)"
        around, unvisited = [], []
        for action in DIRS:
            dx, dy = ACTIONS[action]
            nx, ny = x + dx, y + dy
            tile = grid[ny][nx] if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]) else "#"
            desc = TILE_DESC.get(tile, tile)
            seen = (nx, ny) in self.visited
            around.append(f"- {action}: {desc}" + (" (already visited)" if seen and tile != "#" else ""))
            if tile != "#" and not seen:
                unvisited.append(action)
        hist = "; ".join(f"{a} -> {f}" for a, f in self.history[-12:]) or "(start)"
        return f"""You are playing a grid-world game. Symbols: @ you, # wall, . floor,
S start, E exit, r/b/g keys, R/B/G locked doors, o shield orb, * gem,
~ ember floor, p portal. Some rules of this world are hidden; your memory
notes and the feedback messages tell you what you have learned.
Goal: reach the exit E. Stepping on an item picks it up.

Memory notes:
{notes}

Grid:
{obs['grid']}

You are at row {y}, column {x}. Inventory: {obs['inventory']}
Last feedback: {obs['feedback']}
Around you:
{chr(10).join(around)}
Open directions you have NOT visited yet: {', '.join(unvisited) if unvisited else 'none - backtrack to find new cells'}
Distinct cells visited so far: {len(self.visited)}
Your recent moves (action -> result): {hist}

Rules for moving:
- If feedback says a wall blocks you, that direction is a wall from that cell. Never repeat a blocked move.
- Prefer directions listed as not visited yet. Explore new cells instead of pacing back and forth between two cells.
Reply with exactly ONE action word: up, down, left, or right."""

    def act(self, obs):
        if self._pending is not None:
            self.history.append((self._pending, obs["feedback"]))
        text = self.model_fn(self._prompt(obs))
        low = (text or "").lower()
        for action in DIRS:
            if action in low:
                self._pending = action
                return action
        self._pending = "wait"
        return "wait"
