"""Human-written reference shell (Arm D) — same interface as the model's V2 shell.
The model (mind) makes every final decision; this code only parses, retrieves
memory, annotates candidate moves, asks, and parses the reply."""
import re
from agents import _parse_grid

ACTIONS = ["up", "down", "left", "right", "wait"]
DIRS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0), "wait": (0, 0)}
TILE_WORDS = {"r": "red key", "b": "blue key", "g": "green key", "R": "red door",
              "B": "blue door", "G": "green door", "~": "ember floor", "o": "shield orb",
              "*": "shining gem", "p": "portal", "E": "exit", "#": "wall", ".": "floor", "S": "start"}

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory or {}
        self.model_calls = 0

    def _entries_text(self):
        out = []
        for e in self.memory.get("entries", []):
            if isinstance(e, dict):
                out.append(str(e.get("statement", "")) + " [evidence: " + str(e.get("evidence_quote", "")) + "]")
            else:
                out.append(str(e))
        return out

    def _retrieve(self, obs, grid):
        texts = self._entries_text()
        if not texts:
            return "(no long-term memory)"
        present = set("".join(grid)) | set(obs.get("inventory", []))
        scored = []
        for t in texts:
            low = t.lower()
            score = sum(1 for ch in present if ch in TILE_WORDS and TILE_WORDS[ch].split()[0] in low)
            if obs.get("level", "") in t:
                score += 1
            scored.append((score, t))
        scored.sort(key=lambda x: -x[0])
        return "\n".join("- " + t for _, t in scored[:10])

    def _candidates(self, grid, pos):
        x, y = pos
        lines = []
        for a in ACTIONS:
            dx, dy = DIRS[a]
            tx, ty = x + dx, y + dy
            ch = grid[ty][tx] if 0 <= ty < len(grid) and 0 <= tx < len(grid[ty]) else "#"
            lines.append(f"{a}: steps onto '{ch}' ({TILE_WORDS.get(ch, 'unknown')})")
        return "\n".join(lines)

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        prompt = f"""You are playing a grid game. Choose the single best next action.

Level: {obs.get('level')}  Position (column, row): {pos}  Steps: {obs.get('steps')}
Inventory: {obs.get('inventory')}
Last feedback: {obs.get('feedback')}

Grid (@ is you):
{obs['grid']}

What your long-term memory says (learned in your earlier life - trust the evidence):
{self._retrieve(obs, grid)}

Candidate moves:
{self._candidates(grid, pos)}

Rules: never step on a tile your memory says kills you unless your memory also says you are protected.
Prefer moves that collect needed keys/items, then open doors, then reach the exit. Do not repeat a move that just failed.
Reply with exactly ONE action word: up, down, left, right or wait."""
        reply = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        m = re.search(r"\b(up|down|left|right|wait)\b", str(reply).lower())
        return m.group(1) if m else "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
