"""Improvement round for the AGI Brick Groq life (approved by Umer 2026-11-24).

The base life (agi_brick_groq.py) is NOT changed. This file sits on top of it
and adds the five approved changes:

  1. Truer learning: the learning set gains L5, a level whose exit is
     gem-sealed and whose gem is NOT on the main path - V1 can meet the
     sealed exit first and must earn the true gem rule by living.
  2. The mind audits its own notes: each note is marked PROVED or GUESSED
     by the mind, in its own words, with its proof line from its own record
     (checked word for word, like Gate 1). We never touch a note's rule.
  3. Practice league: after V2 is written, it plays NEW practice levels
     (L4, L6, P1, P2 - never the exam levels) and gets a full marks report:
     score, steps, loops (cells visited twice), crash line.
  4. Keep only the better one + generations: a new shell stays only if its
     practice total beats the best so far. V1 plays the same practice
     levels once - its total is the bar. The loop stops when the mind says
     EXAM, or when 5 generations / 10 design tries are used (fixed caps).
     The MIND leads: it asks for its marks and decides REDESIGN or EXAM.
  5. Exam check plays: after the normal exam (unchanged), arms B, C and D
     play the same exam levels 2 more times. Every play is saved and
     reported, so one lucky or unlucky game cannot flip the story.

Purity is unchanged: same frozen mind, V2 writes itself, nothing is handed
to it (no V1 code, no fixed notes, no goal/legend/history), the
empty-memory arm still runs, and there is no practice on the exam levels.
"""
import copy
import json
import re

import gridworld
import agi_brick_groq as ab
from gridworld import GridWorld
from agents import _parse_grid
from memory_agent import MemoryAgent

# ---------------------------------------------------------------- levels
# Two NEW practice levels, added to the world's table by this file only.
# (Checked before delivery: the planner wins both; on P2 the exit stays
# sealed until the gem is held - with the gem walled off it cannot be won.)
PRACTICE_MAPS = {
    # Door R (needs the b key; r is a decoy), the shield orb sits behind the
    # door, then a full ember band, then the exit.
    "P1": [
        "############",
        "#S..r#.....#",
        "#.b..#..o..#",
        "#....R.....#",
        "#....#.....#",
        "#~~~~~~~~~~#",
        "#..........#",
        "#....E.....#",
        "############",
    ],
    # A portal is the only way down; the exit is gem-sealed; an ember patch
    # can be crossed with the orb or walked around without it.
    "P2": [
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
    ],
}
for _k, _v in PRACTICE_MAPS.items():
    gridworld.LEVELS.setdefault(_k, _v)

LEARN_LEVELS = ["L1", "L2", "L3", "L5"]   # L5 added: the gem rule is earned there
EXAM_LEVELS = ["L1", "L2", "L3"]
PRACTICE_LEVELS = ["L4", "L6", "P1", "P2"]
MAX_GENERATIONS = 5
MAX_TRIES = 10


# ---------------------------------------------------------------- phase 1+
def phase_learn_plus(mind):
    """Learning with the bigger set (L1, L2, L3, L5), then the exam set is
    restored so Arm A, the arms and the summary still see L1-L3 only.
    One retry after a wait if the budget cuts learning; levels that stay
    unplayed are marked loudly (learning_cut.json), never silently."""
    saved = ab.LEVELS
    ab.LEVELS = list(LEARN_LEVELS)
    try:
        try:
            logs = ab.phase_learn(mind)
        except ab.BudgetExhausted:
            print("[learn+] budget cut learning - waiting 240s, one retry")
            import time as _time
            _time.sleep(240)
            logs = ab.phase_learn(mind)
        played = {e["level"] for e in logs}
        missing = [lv for lv in LEARN_LEVELS if lv not in played]
        if missing:
            ab.save("learning_cut.json", {"missing_levels": missing})
            print(f"[learn+] CUT: levels never played: {missing} - marked in learning_cut.json")
        return logs
    finally:
        ab.LEVELS = saved
def phase_audit(mind, logs, mem_v1):
    """VNEXT audit (World 2): the mind re-judges each of its own notes under
    harder questions. For every note it must restate the claim as IF-THEN,
    name a supporting line AND any line that speaks AGAINST it, and name
    what would prove it wrong - then SEARCH the record for that falsifying
    event and report whether it happened. PROVED requires a support line,
    no standing contradiction, and the falsifying event absent. A claim
    too soft to have a falsifier stays GUESSED. Our code checks FORM only:
    every line the mind names is an exact copy from its life record, and
    every note is answered. It never judges whether the verdict is right,
    and it never edits a note's rule. Life 4: the falsifier must be the
    event that would hurt the claim MOST (a specific rival event, not a
    bare negation), and a PROVED mark must show the record line CLOSEST
    to that event - the search made visible, still checked as form only."""
    if mem_v1.get("audit"):
        return mem_v1
    record = ab.life_record(logs)
    notes = mem_v1["notes"]
    complaint = ""
    marks = {}
    for rnd in range(2):
        prompt = f"""Here are the memory notes you wrote about your life in the grid world.
Judge EACH note again, harder this time. For each note return:
- "claim": the rule restated by you as one IF-THEN sentence ("If ..., then ...").
- "proof": ONE line from your life record below that SUPPORTS the claim, copied EXACTLY, word for word. Empty string if no line supports it.
- "against": ONE line from your life record that speaks AGAINST the claim, or shows a case the claim does not cover, copied EXACTLY, word for word. Empty string if there is none.
- "falsifier": the ONE event that would hurt the claim MOST, in your own short words. Not a bare "the claim fails": if the claim names specific things (a key, a door), the falsifier must name a specific rival event with those things (for example, a DIFFERENT key opening that same door). A lazy falsifier makes the claim GUESSED.
- "falsifier_found": now SEARCH your record for that falsifying event. If a line shows it HAPPENED, copy that line EXACTLY here. If it never happened, empty string.
- "closest_line": copy here the ONE line from your record that comes CLOSEST to the falsifying event - the nearest miss. Copied EXACTLY, word for word. This shows your search was real. A PROVED mark without it is dropped.
- "mark": "PROVED" only if a supporting line exists AND no record line contradicts the claim AND the falsifying event never happened AND "closest_line" is filled; otherwise "GUESSED". If your claim is too soft to name a falsifier - if nothing could prove it wrong - mark it "GUESSED".
Return ONLY a JSON list: [{{"id": "n1", "claim": "...", "proof": "...", "against": "...", "falsifier": "...", "falsifier_found": "...", "closest_line": "...", "mark": "PROVED"}}]
{complaint}
YOUR NOTES:
{json.dumps(notes, ensure_ascii=False)}

YOUR LIFE RECORD:
{record}"""
        raw = mind.ask(prompt, tag="notes", max_tokens=3000, temperature=0.1)
        cand = ab.parse_json_any(raw) or []
        marks, bad = {}, []
        for m in cand if isinstance(cand, list) else []:
            nid = str(m.get("id", ""))
            mark = str(m.get("mark", "")).upper()
            proof = str(m.get("proof", ""))
            against = str(m.get("against", ""))
            if mark not in ("PROVED", "GUESSED") or not nid:
                continue
            ffound = str(m.get("falsifier_found", ""))
            closest = str(m.get("closest_line", ""))
            if mark == "PROVED" and proof not in record:
                bad.append(nid)
                continue
            if against and against not in record:
                bad.append(nid)
                continue
            if ffound and ffound not in record:
                bad.append(nid)
                continue
            if closest and closest not in record:
                bad.append(nid)
                continue
            if mark == "PROVED" and not closest:
                bad.append(nid)
                continue
            if mark == "PROVED" and (against or ffound):
                bad.append(nid)
                continue
            marks[nid] = {"mark": mark, "proof": proof, "against": against,
                          "falsifier": str(m.get("falsifier", "")),
                          "falsifier_found": ffound,
                          "closest_line": closest,
                          "claim": str(m.get("claim", ""))}
        print(f"[audit2] round {rnd+1}: marked {len(marks)} of {len(notes)} notes, "
              f"{len(bad)} marks dropped (a named line was not an exact copy)")
        if not bad:
            break
        complaint = (f"COMPLAINT: the marks for these notes were dropped because a line you "
                     f"named was NOT an exact copy from your record, or the mark contradicted "
                     f"its own fields: {bad}. "
                     f"Copy the words exactly, or leave the field empty. "
                     f"A PROVED mark also needs its closest_line filled.")
    for n in notes:
        if n["id"] in marks:
            n["mark"] = marks[n["id"]]["mark"]
            n["proof"] = marks[n["id"]]["proof"]
            n["against"] = marks[n["id"]]["against"]
            n["falsifier"] = marks[n["id"]]["falsifier"]
            n["falsifier_found"] = marks[n["id"]]["falsifier_found"]
            n["closest_line"] = marks[n["id"]]["closest_line"]
            n["claim_if"] = marks[n["id"]]["claim"]
    mem_v1["audit"] = {
        "marked": len(marks),
        "proved": sum(1 for m in marks.values() if m["mark"] == "PROVED"),
        "guessed": sum(1 for m in marks.values() if m["mark"] == "GUESSED"),
        "unmarked": len(notes) - len(marks),
        "contradictions_noted": sum(1 for m in marks.values() if m["against"]),
        "falsifiers_found": sum(1 for m in marks.values() if m["falsifier_found"]),
        "closest_shown": sum(1 for m in marks.values() if m["closest_line"]),
    }
    ab.save("memory_v1.json", mem_v1)
    print(f"[audit2] done: {mem_v1['audit']}")
    return mem_v1

# ---------------------------------------------------------------- practice
def _loops(level, log):
    """Count steps that land on a cell already visited this episode
    (walking in circles), by replaying the episode's own actions."""
    env = GridWorld(level)
    obs = env.observe()
    _, pos = _parse_grid(obs)
    seen = {pos}
    loops = 0
    for st in log:
        a = st["action"] if st["action"] in ab.ACTIONS else "wait"
        obs = env.step(a)
        _, pos = _parse_grid(obs)
        if pos in seen:
            loops += 1
        seen.add(pos)
    return loops


def _trim(ep):
    return {k: ep[k] for k in ("level", "won", "died", "score", "steps", "pickups", "crash")}


def _play_practice_shell(mind, shell_file, mem_v2):
    mod = ab._load_shell(shell_file)
    out = []
    for lv in PRACTICE_LEVELS:
        agent = mod.create_agent(mind.model_fn, copy.deepcopy(mem_v2))
        ep = ab.run_episode(lv, agent, ab.ARM_STEPS)
        rec = _trim(ep)
        rec["loops"] = _loops(lv, ep["log"])
        out.append(rec)
    return out


def _play_practice_v1(mind, logs, mem_v1):
    store = ab.store_from_logs(logs)
    out = []
    for lv in PRACTICE_LEVELS:
        mind.default_tag = "step"
        agent = MemoryAgent(mind.model_fn, mem_v1["notes"], store, lv)
        ep = ab.run_episode(lv, agent, ab.ARM_STEPS)
        rec = _trim(ep)
        rec["loops"] = _loops(lv, ep["log"])
        out.append(rec)
    return out


def _report(recs):
    lines = []
    for r in recs:
        how = "WON" if r["won"] else "DIED" if r["died"] else "TIME OUT"
        line = (f"{r['level']}: {how} - score {r['score']}, steps {r['steps']}, "
                f"loops {r['loops']}, pickups {r['pickups']}")
        if r["crash"]:
            line += f" | CRASH: {r['crash']}"
        lines.append(line)
    return "\n".join(lines)


def _total(recs):
    return sum(r["score"] for r in recs)


def phase_practice(mind, logs, mem_v1, mem_v2):
    """The practice league. State lives in practice.json and every shell is
    kept as shell_gen<N>.py, so a budget stop resumes exactly here."""
    st = ab.load("practice.json", None)
    if st is None:
        st = {"bar": None, "rounds": [], "tries": 0, "best_gen": None,
              "best_total": None, "done": False, "decision": ""}
    if st["done"]:
        return st
    mind.default_tag = "step2"

    # V1's bar on the same practice levels (played once)
    if st["bar"] is None:
        recs = _play_practice_v1(mind, logs, mem_v1)
        st["bar"] = {"total": _total(recs), "levels": recs}
        ab.save("practice.json", st)
        print(f"[practice] V1's bar on the practice levels: total {st['bar']['total']}\n"
              f"{_report(recs)}")

    # generation 1 = the shell Phase 5 already wrote
    if not st["rounds"]:
        gen1 = ab.OUT / "shell_gen1.py"
        gen1.write_text((ab.OUT / "shell_v2.py").read_text())
        recs = _play_practice_shell(mind, gen1, mem_v2)
        st["rounds"].append({"gen": 1, "total": _total(recs), "levels": recs})
        st["best_gen"], st["best_total"] = 1, _total(recs)
        ab.save("practice.json", st)
        print(f"[practice] generation 1: total {_total(recs)} (bar {st['bar']['total']})\n"
              f"{_report(recs)}")

    advice = ab.load("self_advice.txt", "")
    record = ab.life_record(logs)
    complaint = ""
    while not st["done"]:
        gens_left = MAX_GENERATIONS - len(st["rounds"])
        tries_left = MAX_TRIES - st["tries"]
        if gens_left <= 0 or tries_left <= 0:
            st["done"] = True
            st["decision"] = "caps reached"
            break
        latest = st["rounds"][-1]
        history = "\n".join(f"generation {r['gen']}: practice total {r['total']}"
                            for r in st["rounds"])
        decide_prompt = f"""Your new body has been practising on levels that are NOT the exam.
V1 (your old body, with your memory) played the same practice levels. Its total is the bar.

THE BAR (V1): total {st['bar']['total']}
{_report(st['bar']['levels'])}

YOUR GENERATIONS SO FAR:
{history}

YOUR LATEST GENERATION (generation {latest['gen']}, total {latest['total']}):
{_report(latest['levels'])}

You have {gens_left} generations and {tries_left} design tries left.
Decide yourself: do you want to write a new version of your body (REDESIGN),
or is your best body ready for the exam (EXAM)?
Reply with exactly one word on the first line: REDESIGN or EXAM.
You may add one short line after it saying why."""
        choice = None
        for _ in range(2):
            raw = mind.ask(decide_prompt, tag="practice", max_tokens=200, temperature=0.1)
            m = re.search(r"\b(REDESIGN|EXAM)\b", raw or "", re.I)
            if m:
                choice = m.group(1).upper()
                break
            decide_prompt += "\nYour last reply had no clear REDESIGN or EXAM word. Reply with exactly one of those two words on the first line."
        if choice != "REDESIGN":
            st["done"] = True
            st["decision"] = "the mind chose EXAM" if choice == "EXAM" else "no clear decision - stopped"
            break

        # plan in words first (its own plan, from its own record)
        plan_prompt = f"""You chose to redesign your body. BEFORE any code: write your plan in words.
From your own life record and your practice marks below, list: what hurt when your bodies
played (where they were slow, where they walked in circles, where they broke), and what your
new body must therefore do differently. Short plain lines. No code yet.

YOUR PRACTICE MARKS:
{history}
Latest generation:
{_report(latest['levels'])}
The bar (V1): total {st['bar']['total']}

YOUR LIFE RECORD:
{record}"""
        plan = mind.ask(plan_prompt, tag="practice", max_tokens=800, temperature=0.2)

        # write the new shell from its own plan; rejected shells earn a complaint, not a pass
        new_gen = len(st["rounds"]) + 1
        placed = False
        while st["tries"] < MAX_TRIES and not placed:
            code_prompt = f"""{ab.SHELL_SPEC}

YOUR SELF-ADVICE:
{advice}

YOUR OWN PLAN FOR THIS NEW BODY (written by you, from your practice marks):
{plan}

YOUR PRACTICE MARKS SO FAR:
{history}
Latest generation:
{_report(latest['levels'])}
The bar (V1): total {st['bar']['total']}

YOUR LIFE RECORD:
{record}

YOUR MIGRATED MEMORY (what your shell will be given):
{json.dumps(mem_v2, ensure_ascii=False)[:4000]}
{complaint}"""
            raw = mind.ask(code_prompt, tag="shell", max_tokens=4000, temperature=0.2)
            st["tries"] += 1
            src = ab.extract_code(raw)
            tmp = ab.OUT / f"shell_gen{new_gen}_try{st['tries']}.py"
            tmp.write_text(src)
            why = ab.shell_static(src)
            if why is None:
                try:
                    why = ab.shell_smoke(tmp, mem_v2)
                except ab.BudgetExhausted:
                    ab.save("practice.json", st)
                    raise
                except Exception as e:
                    why = "runtime smoke: " + ab.crash_complaint(e)
            if why is not None:
                print(f"[practice] try {st['tries']}: REJECTED - {why}")
                complaint = f"\nCOMPLAINT about your last shell: {why}. Fix exactly that."
                ab.save("practice.json", st)
                continue
            gen_file = ab.OUT / f"shell_gen{new_gen}.py"
            gen_file.write_text(src)
            recs = _play_practice_shell(mind, gen_file, mem_v2)
            st["rounds"].append({"gen": new_gen, "total": _total(recs), "levels": recs})
            if _total(recs) > st["best_total"]:
                st["best_gen"], st["best_total"] = new_gen, _total(recs)
            ab.save("practice.json", st)
            print(f"[practice] generation {new_gen}: total {_total(recs)} "
                  f"(bar {st['bar']['total']}, best {st['best_total']})\n{_report(recs)}")
            placed = True
        if not placed:
            st["done"] = True
            st["decision"] = "design tries used up"
            break

    # the best shell by practice marks becomes the exam body
    best_file = ab.OUT / f"shell_gen{st['best_gen']}.py"
    (ab.OUT / "shell_v2.py").write_text(best_file.read_text())
    st["passed_bar"] = st["best_total"] > st["bar"]["total"]
    ab.save("practice.json", st)
    print(f"[practice] done: best = generation {st['best_gen']} with total {st['best_total']} "
          f"vs V1's bar {st['bar']['total']} - {'PASSED the bar' if st['passed_bar'] else 'did not pass the bar'} "
          f"({st['decision']}). That shell is now shell_v2.py for the exam.")
    return st


# ---------------------------------------------------------------- phase 6+
def phase_check_plays(mind, mem_v2):
    """Arms B, C and D play the exam levels 2 more times. Every play saved."""
    st = ab.load("arms_check.json", {"rounds": []})
    if len(st["rounds"]) >= 2:
        return st
    shell_file = ab.OUT / "shell_v2.py"
    ref_file = ab.OUT / "reference_shell.py"
    ref_file.write_text(ab.REFERENCE_SHELL)
    mind.default_tag = "step2"
    while len(st["rounds"]) < 2:
        rnd = {}
        for name, f, mem in (("B", shell_file, mem_v2),
                             ("C", shell_file, ab.EMPTY_MEMV2),
                             ("D", ref_file, mem_v2)):
            mind.default_tag = f"step2-{name}"
            rnd[name] = [ab._play_shell(mind, f, mem, lv) for lv in EXAM_LEVELS]
            print(f"[check {len(st['rounds'])+1}] arm {name}: "
                  f"wins {sum(r['won'] for r in rnd[name])}/3")
        st["rounds"].append(rnd)
        ab.save("arms_check.json", st)
    return st


# ---------------------------------------------------------------- summary+
def patch_summary(logs, mem_v1):
    """Add the improvement record to run_summary.json and fix its learning
    list to cover every learned level (the base summary only lists L1-L3)."""
    s = ab.load("run_summary.json", None)
    if s is None or s.get("improvement"):
        return s
    seen = []
    for e in logs:
        if e["level"] not in seen:
            seen.append(e["level"])
    s["learning"] = [{"level": lv,
                      "attempts": sum(1 for e in logs if e["level"] == lv),
                      "won": any(e["level"] == lv and e["won"] for e in logs)}
                     for lv in seen]
    practice = ab.load("practice.json", {})
    checks = ab.load("arms_check.json", {"rounds": []})
    s["improvement"] = {
        "audit": mem_v1.get("audit"),
        "practice_bar_v1_total": (practice.get("bar") or {}).get("total"),
        "practice_best_total": practice.get("best_total"),
        "practice_best_generation": practice.get("best_gen"),
        "practice_passed_bar": practice.get("passed_bar"),
        "practice_decision": practice.get("decision"),
        "practice_generations": [{"gen": r["gen"], "total": r["total"]}
                                 for r in practice.get("rounds", [])],
        "check_plays": [{arm: sum(r["won"] for r in rnd[arm]) for arm in ("B", "C", "D")}
                        for rnd in checks.get("rounds", [])],
    }
    ab.save("run_summary.json", s)
    imp = s["improvement"]
    print("\n=== IMPROVEMENT RECORD ===")
    print(f"Note audit: {imp['audit']}")
    print(f"Practice: V1's bar {imp['practice_bar_v1_total']} | best self-made body "
          f"{imp['practice_best_total']} (generation {imp['practice_best_generation']}) | "
          f"passed the bar: {'YES' if imp['practice_passed_bar'] else 'NO'}")
    print(f"Check plays (B/C/D wins per extra round): {imp['check_plays']}")
    return s
