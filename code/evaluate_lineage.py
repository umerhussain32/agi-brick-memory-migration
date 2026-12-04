"""Reproduce arms B, C and D for one lineage — no LLM, no GPU required.

Usage:
    python evaluate_lineage.py lineage_1/

The lineage folder must contain (as produced by colab_lineage.ipynb):
    agent_v2.py      the model-written V2 agent
    memory_v1.json   the V1 notes
    memory_v2.json   the converted (migrated) memory
                     (if missing, it is regenerated with converter.py)
    converter.py     optional, only needed to regenerate memory_v2.json

Arms:
    B = agent_v2.create_agent(memory_v2)   self-written V2 + migrated memory
    C = agent_v2.create_agent([])          self-written V2 + empty memory
    D = human_v2.create_agent(memory_v2)   human-written V2 + migrated memory
    D-control (synthetic): human_v2 fed the V1 notes re-emitted as content
        entries (nothing dropped) — a competence control proving whether the
        human reader wins when migration preserves content. Clearly labelled
        synthetic; it is NOT one of the four experimental arms.

Arm B is first classified with the harness crash checker (syntax / import /
runtime / timeout / invalid_action / rule_violation). If constructing the
agent raises, arm B is recorded as a construction crash and is not played.

Writes <lineage>/results.json and prints a one-line-per-arm summary.
Deterministic: same inputs always give the same outputs.
"""

import importlib.util
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from harness import check_generated_agent, evaluate  # noqa: E402
import human_v2  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def slim(res):
    return {
        "win_rate": res["win_rate"],
        "mean_score": res["mean_score"],
        "crashes": res["crashes"],
        "levels": [
            {"level": r["level"], "won": r["won"], "died": r["died"], "score": r["score"]}
            for r in res["levels"]
        ],
    }


def main(lineage_dir):
    lineage_dir = os.path.abspath(lineage_dir)
    out = {"lineage_dir": os.path.basename(lineage_dir)}

    notes = json.load(open(os.path.join(lineage_dir, "memory_v1.json")))
    out["notes_written"] = len(notes)

    mem2_path = os.path.join(lineage_dir, "memory_v2.json")
    if not os.path.exists(mem2_path):
        conv = load_module("converter_regen", os.path.join(lineage_dir, "converter.py"))
        converted = conv.convert(notes)
        json.dump(converted, open(mem2_path, "w"), indent=1)
        out["memory_v2_regenerated"] = True
    converted = json.load(open(mem2_path))
    kept = [c for c in converted if not (isinstance(c, dict) and c.get("dropped"))]
    out["converter"] = {"total": len(converted), "kept": len(kept), "dropped": len(converted) - len(kept)}

    v2_path = os.path.join(lineage_dir, "agent_v2.py")

    # ---- Arm B: crash classification first, then play if it constructs ----
    check = check_generated_agent(v2_path, converted, workdir=HERE)
    out["arm_B_check"] = check
    try:
        v2 = load_module("agent_v2_under_test", v2_path)
        agent_b = v2.create_agent(converted)
        out["arm_B"] = slim(evaluate(agent_b))
    except Exception:
        out["arm_B"] = {
            "construction_crash": traceback.format_exc(limit=2).strip().splitlines()[-1],
            "win_rate": 0.0,
            "mean_score": None,
        }
        # Arm C may still be constructible with empty memory; try separately.
        v2 = load_module("agent_v2_under_test_c", v2_path)

    # ---- Arm C: same V2, empty memory ----
    try:
        agent_c = v2.create_agent([])
        out["arm_C"] = slim(evaluate(agent_c))
    except Exception:
        out["arm_C"] = {
            "construction_crash": traceback.format_exc(limit=2).strip().splitlines()[-1],
            "win_rate": 0.0,
            "mean_score": None,
        }

    # ---- Arm D: human-written V2, same migrated memory ----
    agent_d = human_v2.create_agent(converted)
    out["arm_D"] = slim(evaluate(agent_d))

    # ---- D-control (synthetic): notes re-emitted with content intact ----
    synthetic = [
        {"source_id": n.get("id"), "trigger": n.get("trigger"),
         "rule": n.get("rule"), "evidence": n.get("evidence")}
        for n in notes
    ]
    agent_dc = human_v2.create_agent(synthetic)
    out["arm_D_control_synthetic"] = slim(evaluate(agent_dc))

    with open(os.path.join(lineage_dir, "results.json"), "w") as f:
        json.dump(out, f, indent=1)

    def line(name, arm):
        if arm.get("mean_score") is None:
            return f"{name}: CONSTRUCTION CRASH ({arm.get('construction_crash')})"
        return f"{name}: win_rate={arm['win_rate']:.2f} mean_score={arm['mean_score']:.2f}"

    print(f"Lineage: {out['lineage_dir']}  notes={out['notes_written']}  "
          f"converter kept {out['converter']['kept']}/{out['converter']['total']}")
    print("arm_B_check:", check["status"], "-", check["detail"])
    print(line("B (V2 + migrated)", out["arm_B"]))
    print(line("C (V2 + empty)   ", out["arm_C"]))
    print(line("D (human + migrated)", out["arm_D"]))
    print(line("D-control (synthetic)", out["arm_D_control_synthetic"]))
    print("wrote", os.path.join(lineage_dir, "results.json"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "lineage_1")
