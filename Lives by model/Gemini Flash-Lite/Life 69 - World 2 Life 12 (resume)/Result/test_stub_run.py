"""Plumbing proof for agi_brick_groq.py - NOT a real result.

Runs the whole life (learn -> notes -> Arm A -> migrate -> shell -> arms ->
summary) with a fake mind whose step answers come from the oracle planner.
If this passes, the pipeline, gates, smoke tests, probe and arms all work;
only the real Groq mind's quality remains untested.
Run: python test_stub_run.py
"""
import ast, json, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from agents import PlannerAgent, RULESET
from gridworld import LEVELS as GW_LEVELS
import agi_brick_groq as ab

TEST_SHELL = '''
import re
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.entries = memory.get("entries", []) if isinstance(memory, dict) else []
        self.record = []
        self.visited = set()
        self.last_action = None
        self.model_calls = 0

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        self.visited.add(pos)
        if self.last_action is not None:
            self.record.append(f"did {self.last_action} -> {obs['feedback']}")
        rows = [list(r) for r in grid]
        rows[pos[1]][pos[0]] = "@"
        grid_txt = "\\n".join("".join(r) for r in rows)
        mem_txt = "\\n".join(
            f"- {e.get('statement') or e.get('rule') or ''} | Evidence: {e.get('evidence_quote', '')}"
            for e in self.entries) or "(empty memory)"
        rec_txt = "\\n".join(self.record[-10:]) or "(start)"
        prompt = f"""You are playing a grid-world game. Reach the exit E.
GRID:
{grid_txt}
INVENTORY: {obs['inventory']}
FEEDBACK: {obs['feedback']}
Memory entries (whole):
{mem_txt}
Your recent moves (action -> result):
{rec_txt}
Cells visited: {len(self.visited)}
Think in a few short lines: where you are, what you hold, which memory entries matter now, your plan.
END your reply with exactly one action word on the final line, alone: up, down, left, right or wait."""
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1
        words = re.findall(r"\\b(up|down|left|right|wait)\\b", (reply or "").lower())
        action = words[-1] if words else "wait"
        self.last_action = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
'''


class FakeMind:
    """Same interface as GroqMind. Step answers = oracle planner (plumbing only)."""

    def __init__(self, out):
        self.out = Path(out)
        self.calls = 0
        self.default_tag = "step"
        self._planner = PlannerAgent(RULESET)

    def _plan(self, prompt):
        m = re.search(r"GRID:\n(.*?)\nINVENTORY:", prompt, re.S) or \
            re.search(r"Grid:\n(.*?)\n\nYou are at", prompt, re.S)
        grid_txt = m.group(1).strip()
        mi = re.search(r"INVENTORY: (\[.*?\])", prompt) or re.search(r"Inventory: (\[.*?\])", prompt)
        inv = ast.literal_eval(mi.group(1)) if mi else []
        rows = grid_txt.split("\n")
        level = None
        for lv, layout in GW_LEVELS.items():
            if len(layout) == len(rows) and all(
                    len(layout[y]) == len(rows[y]) and
                    all(rows[y][x] == "@" or rows[y][x] == layout[y][x]
                        or (rows[y][x] == "." and layout[y][x] in "rbg*oRBG")
                        for x in range(len(rows[y])))
                    for y in range(len(rows))):
                level = lv
                break
        return self._planner.act({"grid": grid_txt, "inventory": inv, "feedback": "", "level": level})

    def ask(self, prompt, tag="step", max_tokens=160, temperature=0.1):
        self.calls += 1
        if tag == "advice":
            return "I lost track of where I was and repeated moves. The new body must show its record."
        if tag == "notes":
            pats = (r"The \w+ key opens the \w+ door\.",
                    r"Your shield orb absorbs the ember heat\. You are safe\.",
                    r"A portal whisks you to another place\.",
                    r"The exit is sealed by a gem-shaped lock\.",
                    r"The ember floor burns you\. You die\.",
                    r"You picked up [A-Za-z ]*?\.")
            seen = []
            for p in pats:
                for s in re.findall(p, prompt):
                    if s not in seen:
                        seen.append(s)
            notes = [{"id": f"n{i+1}", "trigger": "when it matters",
                      "rule": s,
                      "action": f"when you see this in the world, follow this rule: {s}",
                      "evidence_quote": s} for i, s in enumerate(seen[:12])]
            return json.dumps(notes)
        if tag == "migrate":
            raw = prompt.split("<<<MEMORY_V1>>>")[1].split("<<<END>>>")[0]
            mem = json.loads(raw)
            entries = [{"source_id": n["id"], "statement": n["rule"],
                        "action": n.get("action", ""),
                        "evidence_quote": n["evidence_quote"]} for n in mem["notes"]]
            entries += [{"source_id": f"fact{i+1}", "statement": f,
                         "evidence_quote": f} for i, f in enumerate(mem["store"]["facts"])]
            return json.dumps({"format_notes": "fake format", "entries": entries})
        if tag == "shell":
            return TEST_SHELL
        raise ValueError(f"FakeMind: unexpected tag {tag}")

    def model_fn(self, prompt, max_new_tokens=160, temperature=0.1, tag=None):
        self.calls += 1
        action = self._plan(prompt)
        if (tag or self.default_tag) == "step2":
            return f"I follow the plan.\n{action}"
        return action


def main():
    out = Path(tempfile.mkdtemp(prefix="groq_life_stub_"))
    ab.GroqMind = lambda o: FakeMind(o)
    sys.argv = ["agi_brick_groq.py", "--out", str(out)]
    rc = ab.main()
    assert rc == 0
    summary = json.loads((out / "run_summary.json").read_text())
    print("\nSTUB SUMMARY:", json.dumps(summary["arms"], indent=1))
    assert summary["memory_crossed"] is True, "migration must pass"
    assert summary["arms"]["A"]["wins"] == 3, "oracle V1 must win all (plumbing)"
    assert summary["arms"]["B"]["wins"] == 3, "oracle-driven V2 shell must win all (plumbing)"
    assert summary["ablation"]["valid"] is True
    for f in ("learning_logs.json", "memory_v1.json", "memory_v2.json", "shell_v2.py",
              "arms.json", "run_summary.json", "lineage_manifest.json"):
        assert (out / f).exists(), f"missing {f}"
    print(f"STUB RUN PASSED - all phases ran, files in {out}")
    print("NOTE: stub mind is an oracle. This proves plumbing only, never a real result.")


if __name__ == "__main__":
    main()
