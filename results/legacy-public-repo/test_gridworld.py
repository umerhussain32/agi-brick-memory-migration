"""Validation: the game must be solvable WITH the true rules (memory) and
hard WITHOUT them (naive assumptions = empty memory). Run: python3 test_gridworld.py"""

from agents import PlannerAgent
from gridworld import EVAL_LEVELS, NAIVE_RULES, RULESET
from harness import evaluate


def main():
    oracle = evaluate(PlannerAgent(RULESET))
    naive = evaluate(PlannerAgent(NAIVE_RULES))
    print(f"oracle (true rules):  win_rate={oracle['win_rate']:.2f} mean_score={oracle['mean_score']:.1f}")
    for r in oracle["levels"]:
        print(f"  {r['level']}: won={r['won']} score={r['score']} steps={r['steps']}")
    print(f"naive (empty memory): win_rate={naive['win_rate']:.2f} mean_score={naive['mean_score']:.1f}")
    for r in naive["levels"]:
        print(f"  {r['level']}: won={r['won']} died={r['died']} score={r['score']} steps={r['steps']}")

    assert oracle["win_rate"] == 1.0, "oracle must solve every level"
    assert naive["win_rate"] < oracle["win_rate"], "empty memory must do worse"
    assert naive["win_rate"] <= 0.34, "empty memory should fail most levels"
    print("\nPASS: memory matters in this game (oracle 100%, naive <=34%).")


if __name__ == "__main__":
    main()
