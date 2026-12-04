"""Build visual_data.json for the experiment visualizer.

Learning and arm A episodes are REPLAYED from their recorded actions
(the environment is deterministic; replayed feedback is cross-checked
against the recorded feedback). Arms B/C/D/D-control are run live with a
recording wrapper. Every episode becomes a list of steps with player
position, action, feedback and an event class (good / bad / warn / info).
"""

import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from gridworld import ACTIONS, LEVELS, GridWorld  # noqa: E402
import human_v2  # noqa: E402
from migration_checks import check_conversion  # noqa: E402

MAX_STEPS = 120


def classify(feedback, raw_action):
    if raw_action not in ACTIONS:
        return "invalid"
    f = feedback
    if "Level complete" in f:
        return "win"
    if "burns you" in f or "You die" in f:
        return "death"
    if "picked up" in f:
        return "pickup"
    if "opens the" in f:
        return "door"
    if "sealed" in f:
        return "sealed"
    if "portal whisks" in f:
        return "portal"
    if "locked" in f:
        return "locked"
    if "wall blocks" in f:
        return "blocked"
    return "move"


def player_pos(obs):
    for r, row in enumerate(obs["grid"].split("\n")):
        c = row.find("@")
        if c >= 0:
            return [r, c]
    return None


def replay_episode(level_id, actions):
    env = GridWorld(level_id)
    obs = env.observe()
    steps = []
    for action in actions:
        raw = action
        a = action if action in ACTIONS else "wait"
        obs = env.step(a)
        steps.append({"p": player_pos(obs), "a": raw, "f": obs["feedback"],
                      "e": classify(obs["feedback"], raw), "s": obs["score"]})
        if obs["done"]:
            break
    return steps, obs


def run_recorded(level_id, agent):
    env = GridWorld(level_id)
    obs = env.observe()
    steps = []
    crash = None
    while not obs["done"] and obs["steps"] < MAX_STEPS:
        try:
            raw = agent.act(obs)
        except Exception as exc:  # agent crashed mid-episode
            crash = f"{type(exc).__name__}: {exc}"
            steps.append({"p": player_pos(obs), "a": "<crash>", "f": crash,
                          "e": "crash", "s": obs["score"]})
            break
        a = raw if raw in ACTIONS else "wait"
        obs = env.step(a)
        steps.append({"p": player_pos(obs), "a": raw, "f": obs["feedback"],
                      "e": classify(obs["feedback"], raw), "s": obs["score"]})
    return steps, obs, crash


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def episodes_from_logs(path, group):
    out = []
    for ep in json.load(open(path)):
        actions = [t["action"] for t in ep["log"]]
        steps, obs = replay_episode(ep["level"], actions)
        mism = sum(1 for s, t in zip(steps, ep["log"]) if s["f"] != t["feedback"])
        out.append({"group": group, "label": f"{ep['level']} attempt {ep.get('attempt', 1)}",
                    "level": ep["level"], "won": ep["won"], "died": ep["died"],
                    "score": ep["score"], "crash": None, "steps": steps,
                    "feedback_mismatch": mism})
    return out


def arm_episodes(lineage_dir, notes, converted):
    eps = []
    syn = [{"source_id": n.get("id"), "trigger": n.get("trigger"), "rule": n.get("rule"),
            "evidence": n.get("evidence")} for n in notes]
    v2_path = os.path.join(lineage_dir, "agent_v2.py")
    v2 = None
    construct_error = None
    try:
        v2 = load_module(f"v2_{os.path.basename(lineage_dir)}", v2_path)
        v2.create_agent(converted)  # construction probe for arm B
    except Exception as exc:
        construct_error = f"{type(exc).__name__}: {exc}"
    arms = []
    if construct_error:
        arms.append(("Arm B — self V2 + migrated memory", None, construct_error))
        try:
            agent_c = v2.create_agent([])
            arms.append(("Arm C — self V2 + empty memory", agent_c, None))
        except Exception as exc:
            arms.append(("Arm C — self V2 + empty memory", None, f"{type(exc).__name__}: {exc}"))
    else:
        arms.append(("Arm B — self V2 + migrated memory", v2.create_agent(converted), None))
        arms.append(("Arm C — self V2 + empty memory", v2.create_agent([]), None))
    arms.append(("Arm D — human V2 + migrated memory", human_v2.create_agent(converted), None))
    arms.append(("D-control — human V2 + notes intact", human_v2.create_agent(syn), None))
    for group, agent, cerr in arms:
        for level_id in LEVELS:
            if cerr:
                env = GridWorld(level_id)
                obs = env.observe()
                eps.append({"group": group, "label": level_id, "level": level_id,
                            "won": False, "died": False, "score": 0, "crash": cerr,
                            "steps": [{"p": player_pos(obs), "a": "<construct>",
                                       "f": f"Construction crash: {cerr}", "e": "crash", "s": 0}]})
            else:
                steps, obs, crash = run_recorded(level_id, agent)
                eps.append({"group": group, "label": level_id, "level": level_id,
                            "won": obs["won"], "died": obs["died"], "score": obs["score"],
                            "crash": crash, "steps": steps})
    return eps


def main():
    bundle = {"levels": {k: list(v) for k, v in LEVELS.items()}, "lineages": []}
    for i in (1, 2, 3, 4):
        d = os.path.join(HERE, f"lineage_{i}")
        if not os.path.isdir(d):
            continue
        notes = json.load(open(os.path.join(d, "memory_v1.json")))
        converted = json.load(open(os.path.join(d, "memory_v2.json")))
        rs_path = os.path.join(d, "run_summary.json")
        if os.path.exists(rs_path):
            summary = json.load(open(rs_path))["phases"]
        else:  # lineage 1 predates the one-click notebook; rebuild from logs
            pl = json.load(open(os.path.join(d, "pilot_logs.json")))
            aa = json.load(open(os.path.join(d, "arm_a_logs.json")))
            summary = {
                "learning": [[e["level"], e.get("attempt", 1), e["won"], e["died"], e["score"]] for e in pl],
                "arm_A": [[e["level"], e["won"], e["died"], e["score"]] for e in aa],
            }
        results = json.load(open(os.path.join(d, "results.json")))
        ok, report = check_conversion(notes, converted)
        eps = []
        eps += episodes_from_logs(os.path.join(d, "pilot_logs.json"), "Learning (V1, no memory)")
        eps += episodes_from_logs(os.path.join(d, "arm_a_logs.json"), "Arm A — V1 + its own notes")
        eps += arm_episodes(d, notes, converted)
        lin = {
            "id": i,
            "episodes": eps,
            "notes": [{"id": n.get("id"), "trigger": n.get("trigger"), "rule": n.get("rule"),
                       "evidence": n.get("evidence"), "conv": report.get(n.get("id"))} for n in notes],
            "conversion_ok": ok,
            "kept_flag": sum(1 for c in converted if not (isinstance(c, dict) and c.get("dropped"))),
            "converted_total": len(converted),
            "rules_from_converted": human_v2.extract_rules(converted),
            "rules_from_notes": human_v2.extract_rules(
                [{"trigger": n.get("trigger"), "rule": n.get("rule"), "evidence": n.get("evidence")} for n in notes]),
            "learning": summary["learning"],
            "arm_A": summary["arm_A"],
            "results": {k: results[k] for k in ("arm_B", "arm_C", "arm_D", "arm_D_control_synthetic", "arm_B_check")},
        }
        bundle["lineages"].append(lin)
        mism = sum(e.get("feedback_mismatch", 0) for e in eps)
        print(f"lineage {i}: {len(eps)} episodes, replay feedback mismatches: {mism}")
    with open(os.path.join(HERE, "visual_data.json"), "w") as f:
        json.dump(bundle, f)
    print("wrote visual_data.json", os.path.getsize(os.path.join(HERE, "visual_data.json")) // 1024, "KB")


if __name__ == "__main__":
    main()
