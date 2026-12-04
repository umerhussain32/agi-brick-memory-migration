import sys
sys.path.insert(0, "/home/hatch/workspace/research/memory-migration/groq_life")
import gridworld
from gridworld import GridWorld, RULESET
from agents import PlannerAgent
import improve2 as imp2

def planner_wins(level, mutate=None, steps=300):
    env = GridWorld(level)
    if mutate:
        mutate(env)
    agent = PlannerAgent(dict(RULESET))
    obs = env.observe()
    n = 0
    while not obs["done"] and n < steps:
        obs = env.step(agent.act(obs))
        n += 1
    return obs["won"], obs["score"], n

def replace_char(ch, new):
    def m(env):
        for y, row in enumerate(env.static):
            for x, c in enumerate(row):
                if c == ch:
                    env.static[y][x] = new
                    return
    return m

ok = True
for lv in ["Q1", "Q2", "Q3", "Q4"]:
    w, s, n = planner_wins(lv)
    print(f"{lv}: planner won={w} score={s} steps={n}")
    ok &= w

tests = [
    ("Q1", replace_char("b", "."), "no key -> door stays shut"),
    ("Q2", replace_char("o", "."), "no orb -> fire kills"),
    ("Q3", replace_char("p", "."), "one portal removed -> no way across"),
    ("Q4", replace_char("*", "#"), "gem walled off -> exit stays sealed"),
]
for lv, mut, why in tests:
    w, s, n = planner_wins(lv, mutate=mut)
    print(f"{lv} forcing ({why}): won={w} (must be False)")
    ok &= (not w)

print("ALL LADDER CHECKS PASSED" if ok else "SOME CHECK FAILED")
sys.exit(0 if ok else 1)
