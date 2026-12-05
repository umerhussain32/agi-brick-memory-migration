"""A persistent memory module for the LLM player (the user's LangChain-style
memory proposal, 2026-11-06).

The baseline LLMAgent is amnesiac: every attempt starts from zero and it
keeps no map. This module adds the missing organ:

- MemoryStore: a persistent store that survives across attempts.
  * facts: verbatim hard-event lines harvested mechanically from feedback
    (pickups, door openings, deaths, portal jumps, sealed exit) — evidence,
    not summaries.
  * death_tiles: per level, the exact cells where the player died.
  * visited: per level, every cell ever visited (the map it never had).
  * attempts: one summary line per finished attempt.
- MemoryAgent: an LLMAgent whose prompt gains a LONG-TERM MEMORY section
  built from the store (facts + death warnings + map size + past attempts
  on this level). The model remains the only decision-maker.
"""

from agents import LLMAgent, _parse_grid
from gridworld import ACTIONS, LEVELS, GridWorld

FACT_MARKERS = ("picked up", "opens the", "burns you", "You die",
                "portal whisks", "sealed", "Level complete")


class MemoryStore:
    def __init__(self):
        self.facts = []          # verbatim evidence lines
        self.death_tiles = {}    # level -> set of (x, y)
        self.death_symbols = set()  # tile symbols that have killed (e.g. '~')
        self.death_contexts = []    # (symbol, frozenset(inventory at death))
        self.visited = {}        # level -> set of (x, y)
        self.attempts = []       # summary dicts

    def ingest(self, level, attempt_no, episode):
        """Replay a finished episode and harvest facts, deaths, visited."""
        env = GridWorld(level)
        obs = env.observe()
        _, pos = _parse_grid(obs)
        self.visited.setdefault(level, set()).add(pos)
        for step in episode["log"]:
            action = step["action"] if step["action"] in ACTIONS else "wait"
            obs = env.step(action)
            _, pos = _parse_grid(obs)
            self.visited[level].add(pos)
            fb = step["feedback"]
            if any(m in fb for m in FACT_MARKERS):
                line = f"[{level} attempt {attempt_no}] {fb}"
                if line not in self.facts:
                    self.facts.append(line)
            if "burns you" in fb or "You die" in fb:
                self.death_tiles.setdefault(level, set()).add(pos)
                symbol = LEVELS[level][pos[1]][pos[0]]
                self.death_symbols.add(symbol)
                self.death_contexts.append((symbol, frozenset(obs["inventory"])))
        self.attempts.append({"level": level, "attempt": attempt_no,
                              "won": episode["won"], "died": episode["died"],
                              "score": episode["score"]})

    def section_for(self, level, pos):
        """The LONG-TERM MEMORY prompt section for this level/position."""
        lines = ["LONG-TERM MEMORY (from your memory module — this persists across attempts):"]
        past = [a for a in self.attempts if a["level"] == level]
        if past:
            lines.append("Your previous attempts at THIS level: " + "; ".join(
                f"attempt {a['attempt']}: {'WON' if a['won'] else 'died' if a['died'] else 'ran out of time'} (score {a['score']})"
                for a in past))
        deaths = self.death_tiles.get(level, set())
        if deaths:
            lines.append("Cells where you DIED on this level before (never step there again): "
                         + ", ".join(f"row {y}, column {x}" for x, y in sorted(deaths)))
            x, y = pos
            near = [(x + dx, y + dy) for dx, dy in ACTIONS.values() if (x + dx, y + dy) in deaths]
            if near:
                lines.append("WARNING: a neighbouring cell is one where you died before. Do NOT move onto it.")
        seen = self.visited.get(level, set())
        lines.append(f"Map memory: you have visited {len(seen)} distinct cells of this level across all attempts.")
        facts = [f for f in self.facts if f.startswith(f"[{level} ")]
        other = [f for f in self.facts if not f.startswith(f"[{level} ")]
        shown = facts[-14:] + other[-6:]
        if shown:
            lines.append("Hard facts your module recorded (the world's own words — trust these):")
            lines += [f"- {f}" for f in shown]
        return "\n".join(lines)

    def to_dict(self):
        return {
            "facts": self.facts,
            "death_tiles": {k: sorted([list(p) for p in v]) for k, v in self.death_tiles.items()},
            "death_symbols": sorted(self.death_symbols),
            "death_contexts": [[sym, sorted(inv)] for sym, inv in self.death_contexts],
            "visited_counts": {k: len(v) for k, v in self.visited.items()},
            "attempts": self.attempts,
        }


class MemoryAgent(LLMAgent):
    """LLMAgent + the persistent store in its prompt. Same interface.

    Includes the store's REFLEX (added 2026-11-07): if the model's chosen
    move would step onto a tile where this life has already died, the
    module blocks it (returns 'wait' once) and tells the model why on the
    next step. A spinal reflex, not a decision: the store remembers death,
    the reflex enforces it, the model still chooses every real move. This
    keeps the learner alive long enough to explore the safe area and gain
    experiences (e.g. the shield orb) that pure diving never reaches.
    """

    def __init__(self, model_fn, memory, store, level):
        super().__init__(model_fn, memory)
        self.store = store
        self.level = level
        self._veto = False
        self.vetoes = 0

    def _prompt(self, obs):
        base = super()._prompt(obs)
        _, pos = _parse_grid(obs)
        section = self.store.section_for(self.level, pos)
        if self._veto:
            section += ("\nBLOCKED: your memory module just stopped your last move — it stepped onto a tile "
                        "where you died before. Choose a DIFFERENT direction this time.")
            self._veto = False
        return base.replace("\nRules for moving:", f"\n{section}\n\nRules for moving:")

    def act(self, obs):
        action = super().act(obs)
        if action in ACTIONS and action != "wait":
            _, pos = _parse_grid(obs)
            x, y = pos
            dx, dy = ACTIONS[action]
            tx, ty = x + dx, y + dy
            rows = obs["grid"].split("\n")
            symbol = rows[ty][tx] if 0 <= ty < len(rows) and 0 <= tx < len(rows[ty]) else "#"
            known_death = (tx, ty) in self.store.death_tiles.get(self.level, set())
            deadly_kind = symbol in self.store.death_symbols
            if known_death or deadly_kind:
                # The reflex blocks repeating a fatal step IN THE SAME STATE.
                # Carrying something it did not have when it died is a new
                # state: allow one probe step and let the world teach the
                # truth (this is how a shield orb's protection gets learned
                # instead of being blocked forever by the blunt reflex).
                current = frozenset(obs["inventory"])
                contexts = [inv for sym, inv in self.store.death_contexts if sym == symbol]
                if contexts and all(current - inv for inv in contexts):
                    return action
                self._pending = "wait"
                self._veto = True
                self.vetoes += 1
                return "wait"
        return action
