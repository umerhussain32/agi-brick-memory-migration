"""Run experiment arms B and C locally (no Colab / no LLM needed).

Arm B: model-written V2 (agent_v2.py) + migrated memory (memory_v2.json,
  produced by the model's converter in Step 6b).
Arm C: same V2 + EMPTY memory ([]).
Reference: V2 + original V1 notes (memory_v1.json) — already reported
  2026-11-05 as 0 wins, mean -86.3; re-run here as a runner sanity check.

Usage: python3 run_arms_bc.py [--arm B|C|ref]  (default: all available)
Writes results to arms_bc_results.json. Arm B is skipped with a clear
"missing" status if memory_v2.json / converter.py have not arrived yet —
never fabricate it.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from harness import evaluate  # noqa: E402

V2_PATH = os.path.join(HERE, "agent_v2.py")
OUT_PATH = os.path.join(HERE, "arms_bc_results.json")


def load_v2():
    spec = importlib.util.spec_from_file_location("agent_v2", V2_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_arm(mod, name, memory):
    agent = mod.create_agent(memory)
    result = evaluate(agent)
    result["arm"] = name
    result["memory_type"] = type(memory).__name__
    try:
        result["memory_len"] = len(memory)
    except TypeError:
        result["memory_len"] = None
    return result


def main():
    only = sys.argv[sys.argv.index("--arm") + 1] if "--arm" in sys.argv else None
    mod = load_v2()
    results = {}
    if os.path.exists(OUT_PATH):
        with open(OUT_PATH) as f:
            results = json.load(f)

    # Reference (sanity check): V2 + V1 notes
    if only in (None, "ref"):
        with open(os.path.join(HERE, "memory_v1.json")) as f:
            notes = json.load(f)
        results["ref_V2_plus_memory_v1"] = run_arm(mod, "ref", notes)

    # Arm C: V2 + empty memory — runnable right now, needs no converter.
    if only in (None, "C"):
        results["arm_C_V2_empty_memory"] = run_arm(mod, "C", [])

    # Arm B: V2 + migrated memory — only if the converter output exists.
    if only in (None, "B"):
        v2mem = os.path.join(HERE, "memory_v2.json")
        if os.path.exists(v2mem):
            with open(v2mem) as f:
                migrated = json.load(f)
            results["arm_B_V2_migrated_memory"] = run_arm(mod, "B", migrated)
        else:
            results["arm_B_V2_migrated_memory"] = {
                "arm": "B",
                "status": "missing",
                "detail": "memory_v2.json not present yet — Step 6b converter not received",
            }

    with open(OUT_PATH, "w") as f:
        json.dump(results, f, indent=1)
    for k, v in results.items():
        if v.get("status") == "missing":
            print(k, "-> MISSING:", v["detail"])
        else:
            print(k, "-> wins", v["win_rate"], "mean_score", round(v["mean_score"], 1),
                  "crashes", v["crashes"],
                  "per-level", [(r["level"], r["won"], r["score"]) for r in v["levels"]])


if __name__ == "__main__":
    main()
