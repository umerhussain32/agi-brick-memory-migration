import sys
sys.path.insert(0, "/home/hatch/workspace/research/memory-migration/groq_life")
import gridworld
from gridworld import GridWorld, RULESET
from agents import PlannerAgent
import agi_brick_groq as ab

P1 = [
    "############",
    "#S..r#.....#",
    "#.b..#..o..#",
    "#....R.....#",
    "#....#.....#",
    "#~~~~~~~~~~#",
    "#..........#",
    "#....E.....#",
    "############",
]
P2 = [
    "############",
    "#S..o......#",
    "#..........#",
    "#..p.......#",
    "############",
    "#..........#",
    "#..*..~~...#",
    "#.....~~.E.#",
    "#..p.......#",
    "############",
]
gridworld.LEVELS["P1"] = P1
gridworld.LEVELS["P2"] = P2

def planner_wins(level, block_gem=False, steps=300):
    env = GridWorld(level)
    if block_gem:
        for y, row in enumerate(env.static):
            for x, ch in enumerate(row):
                if ch == "*":
                    env.static[y][x] = "#"
    agent = PlannerAgent(dict(RULESET))
    obs = env.observe()
    n = 0
    while not obs["done"] and n < steps:
        obs = env.step(agent.act(obs))
        n += 1
    return obs["won"], obs["score"], n

for lv in ["L4", "L5", "L6", "P1", "P2"]:
    w, s, n = planner_wins(lv)
    print(f"{lv}: planner won={w} score={s} steps={n}")
    assert w, f"{lv} NOT winnable"

# gem forcing: with the gem walled off, the planner must NOT win gem levels
for lv in ["L5", "L6", "P2"]:
    w, s, n = planner_wins(lv, block_gem=True)
    print(f"{lv} gem blocked: won={w} (must be False)")
    assert not w, f"{lv} can be won without the gem - not forcing"

# L5 scripted walk: fetch g key, open G door, walk to E WITHOUT the gem -> sealed feedback
env = GridWorld("L5")
for a in ["right", "right", "right", "down", "down", "right", "right", "right", "down", "down"]:
    obs = env.step(a)
print("L5 walk-to-exit feedback:", obs["feedback"])
assert "sealed" in obs["feedback"], "L5 exit did not present as sealed"
# then fetch the gem and return -> win
for a in ["up", "up", "right", "right", "down", "down", "down"]:
    obs = env.step(a)
print("L5 after gem feedback:", obs["feedback"], "| won:", obs["won"])
assert obs["won"], "L5 not won after gem"
print("ALL LEVEL CHECKS PASSED")
