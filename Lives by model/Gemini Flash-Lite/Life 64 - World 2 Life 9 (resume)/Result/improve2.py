"""Improvement round 2 for the AGI Brick Groq life (approved by Umer
2026-11-24, after round 1's run the same day).

Round 1's run showed four failure causes, all checked from its saved files:
  1. A lost probe gave the mind only a score - it never saw its own probe
     play, so it could not learn why it lost. The probe failed all 6 tries.
  2. Every new shell was written from zero - good parts were lost and the
     same coding slip came back twice.
  3. The practice levels were too hard - the shell died almost everywhere
     (generation 1: -189), the marks taught it almost nothing, and the
     redesign went BACKWARDS (generation 2: -245).
  4. Practice spent the whole day's token pool (~1.9M) - the exam never
     ran. Round 1 capped generations and tries, but not tokens.

Round 2 fixes exactly those four, inside the same purity line (same frozen
mind, V2 writes itself, no V1 code shown, no goal/legend/history handed in,
no practice on the exam levels, the empty-memory arm still runs):

  1. Probe feedback: after a lost probe, the next design try receives the
     full step record of the mind's OWN probe game (its own lived play).
  2. Edit-the-best: every redesign starts from the mind's OWN best shell
     code so far and edits it, instead of rewriting from zero. (If a best
     shell is already on file from an earlier round it seeds the start;
     in a fresh life the first scored shell becomes the candidate.)
  3. A practice LADDER, easy -> hard, one new rule per rung:
     Q1 plain key-door, Q2 fire + shield orb, Q3 portal, Q4 gem-sealed
     exit. V1 plays the ladder once - its total is the bar.
  4. Token caps fixed in advance: the shell phase may spend at most
     SHELL_TOKEN_CAP tokens and the practice phase at most
     PRACTICE_TOKEN_CAP tokens (measured on the pool's own usage file).
     When a cap is reached the phase stops cleanly, keeps its best, and
     the EXAM still runs on what is left. The exam is never starved again.

Also: probe tries go from 6 to 12, and when practice ends, the best shell
re-takes the entry probe once - the record states plainly which shell
passed the probe, and when.

Nothing here promises a win. It promises a fair road and an exam that
always happens.
"""
import copy
import json
import re

import gridworld
import agi_brick_groq as ab
import improve as imp
from gridworld import GridWorld
from memory_agent import MemoryAgent

# ---------------------------------------------------------------- levels
# The practice ladder: four NEW levels, one new rule per rung, easy -> hard.
# (Checked before delivery: the planner wins all four; Q1 cannot be won
# without the key, Q2 cannot be won without the orb, Q3 cannot be won if a
# portal is removed, Q4 cannot be won with the gem walled off.)
LADDER_MAPS = {
    # Q1 - plain key-door: fetch b, open R, reach E. Nothing else.
    "Q1": [
        "############",
        "#S..b#.....#",
        "#....#.....#",
        "#....R..E..#",
        "#....#.....#",
        "#....#.....#",
        "############",
    ],
    # Q2 - fire: a full ember band; the shield orb sits on the start side.
    "Q2": [
        "############",
        "#S..o......#",
        "#..........#",
        "#~~~~~~~~~~#",
        "#..........#",
        "#....E.....#",
        "############",
    ],
    # Q3 - portal: a full wall; the portal pair is the only way across.
    "Q3": [
        "############",
        "#S...p.....#",
        "#..........#",
        "############",
        "#..........#",
        "#....p..E..#",
        "############",
    ],
    # Q4 - gem: the gem sits off the path; the exit room is entered from
    # below and its exit stays sealed until the gem is held. A small ember
    # patch can be walked around.
    "Q4": [
        "############",
        "#S......#..#",
        "#..*....#E.#",
        "#.......#..#",
        "#..~~...#..#",
        "#..~~......#",
        "#..........#",
        "############",
    ],
}
for _k, _v in LADDER_MAPS.items():
    gridworld.LEVELS.setdefault(_k, _v)

LADDER_LEVELS = ["Q1", "Q2", "Q3", "Q4"]
EXAM_LEVELS = ["L1", "L2", "L3"]
MAX_PROBE_TRIES = 12
MAX_GENERATIONS = 5
MAX_TRIES = 10
SHELL_TOKEN_CAP = 500_000
PRACTICE_TOKEN_CAP = 600_000


# ---------------------------------------------------------------- tokens
def _tokens_total():
    """Every token the pool has spent, all days, from its own usage file.
    Phases measure their spend as a rise in this number, so a restored
    usage file from an earlier day never blocks a new day's work."""
    u = ab.load("usage_pool.json", {})
    return sum(int(d.get("tokens", 0)) for day in u.values() for d in day.values())


# ---------------------------------------------------------------- helpers
def _probe_record(ep):
    """The mind's own probe game, as plain lines it can learn from."""
    lines = [f"step {i}: did {st['action']} -> {st['feedback']}"
             for i, st in enumerate(ep["log"], 1)]
    return "\n".join(lines)[:3000]


def _play_shell_levels(mind, shell_file, mem_v2, levels):
    mod = ab._load_shell(shell_file)
    out = []
    for lv in levels:
        agent = mod.create_agent(mind.model_fn, copy.deepcopy(mem_v2))
        ep = ab.run_episode(lv, agent, ab.ARM_STEPS)
        rec = imp._trim(ep)
        rec["loops"] = imp._loops(lv, ep["log"])
        out.append(rec)
    return out


def _play_v1_levels(mind, logs, mem_v1, levels):
    store = ab.store_from_logs(logs)
    out = []
    for lv in levels:
        mind.default_tag = "step"
        agent = MemoryAgent(mind.model_fn, mem_v1["notes"], store, lv)
        ep = ab.run_episode(lv, agent, ab.ARM_STEPS)
        rec = imp._trim(ep)
        rec["loops"] = imp._loops(lv, ep["log"])
        out.append(rec)
    return out


# ---------------------------------------------------------------- phase 5 (round 2)
def phase_shell2(mind, logs, mem_v2):
    """The entry test, round 2: up to 12 tries; a lost probe hands the mind
    its own probe record; every try after a scored shell edits the best
    shell so far. State lives in checks2.json + shell_r2_best.py, so a
    budget stop resumes exactly here. Round 1's best shell is candidate
    zero - if nothing in round 2 beats it, it stays the exam body."""
    checks2 = ab.load("checks2.json", {})
    st = checks2.get("probe2")
    if st and st.get("finished"):
        return (ab.OUT / "shell_v2.py").read_text(), checks2
    if st is None:
        # candidate zero: round 1's best shell, with its known probe score
        r1 = ab.load("checks.json", {}).get("probe", {})
        r1_scores = [h["score"] for h in r1.get("history", []) if h.get("stage") == "probe"]
        best_file = ab.OUT / "shell_r2_best.py"
        cur = ab.OUT / "shell_v2.py"
        if cur.exists() and not best_file.exists():
            best_file.write_text(cur.read_text())
        st = {"finished": False, "passed": False, "history": [],
              "best_score": max(r1_scores) if r1_scores else -10 ** 9,
              "best_source": "round 1 best shell" if r1_scores else "",
              "start_tokens": _tokens_total(), "decision": ""}
        checks2["probe2"] = st
        ab.save("checks2.json", checks2)

    advice = ab.load("self_advice.txt", None)
    if not advice:
        advice = mind.ask("You are about to design a new body (an agent shell) for yourself, to play the "
                          "same grid world again with your migrated memory. In under 200 words, tell your "
                          "future self plainly: what did you lose track of in this life, and what must the "
                          "new body do better? No code.", tag="advice", max_tokens=400, temperature=0.3)
        ab.save("self_advice.txt", advice)
    record = ab.life_record(logs)
    hist = st["history"]
    complaint = ""
    last_probe = None  # (score, record text) of the most recent lost probe

    while len(hist) < MAX_PROBE_TRIES:
        attempt = len(hist) + 1
        if attempt > 1 and _tokens_total() - st["start_tokens"] >= SHELL_TOKEN_CAP:
            st["decision"] = "shell token cap reached"
            print(f"[shell2] token cap reached ({SHELL_TOKEN_CAP}) - keeping the best shell so far")
            break
        best_file = ab.OUT / "shell_r2_best.py"
        edit_block = ""
        if best_file.exists():
            edit_block = (f"\nYOUR BEST SHELL SO FAR (entry-test score {st['best_score']}, "
                          f"{st['best_source']}). Do not rewrite from zero - EDIT this code: "
                          f"keep what works, fix what the complaints and the probe record show.\n"
                          f"<<<YOUR BEST SHELL>>>\n{best_file.read_text()[:6000]}\n<<<END>>>\n")
        probe_block = ""
        if last_probe is not None:
            probe_block = (f"\nYOUR OWN PROBE GAME (your last shell played Level 1 and scored "
                           f"{last_probe[0]}). This is your own lived play - study where it "
                           f"walked in circles, where it wasted steps, and fix exactly that:\n"
                           f"{last_probe[1]}\n")
        prompt = f"""{ab.SHELL_SPEC}

YOUR SELF-ADVICE:
{advice}

YOUR LIFE RECORD (your own lived steps - positions, actions, the world's answers):
{record}

YOUR MIGRATED MEMORY (what your shell will be given):
{json.dumps(mem_v2, ensure_ascii=False)[:4000]}
{edit_block}{probe_block}{complaint}"""
        try:
            raw = mind.ask(prompt, tag="shell", max_tokens=4000, temperature=0.2)
        except ab.BudgetExhausted:
            checks2["probe2"] = st
            ab.save("checks2.json", checks2)
            raise
        src = ab.extract_code(raw)
        tmp = ab.OUT / f"shell_r2_try{attempt}.py"
        tmp.write_text(src)
        why = ab.shell_static(src)
        if why is None:
            try:
                why = ab.shell_smoke(tmp, mem_v2)
            except ab.BudgetExhausted:
                checks2["probe2"] = st
                ab.save("checks2.json", checks2)
                raise
            except Exception as e:
                why = "runtime smoke: " + ab.crash_complaint(e)
        if why is not None:
            print(f"[shell2] attempt {attempt}: REJECTED - {why}")
            hist.append({"attempt": attempt, "stage": "smoke", "note": why})
            complaint = f"\nCOMPLAINT about your last shell: {why}. Fix exactly that."
            checks2["probe2"] = st
            ab.save("checks2.json", checks2)
            continue
        try:
            mod = ab._load_shell(tmp)
            mind.default_tag = "step2"
            agent = mod.create_agent(mind.model_fn, copy.deepcopy(mem_v2))
            ep = ab.run_episode("L1", agent, ab.ARM_STEPS)
        except ab.BudgetExhausted:
            checks2["probe2"] = st
            ab.save("checks2.json", checks2)
            raise
        except Exception as e:
            ep = {"won": False, "score": -80, "crash": ab.crash_complaint(e), "log": []}
        hist.append({"attempt": attempt, "stage": "probe", "won": ep["won"],
                     "score": ep["score"], "note": ep.get("crash") or ""})
        print(f"[shell2] attempt {attempt}: probe {'WON' if ep['won'] else 'lost'} ({ep['score']})")
        if ep["score"] > st["best_score"]:
            st["best_score"] = ep["score"]
            st["best_source"] = f"round 2 try {attempt}"
            (ab.OUT / "shell_r2_best.py").write_text(src)
        checks2["probe2"] = st
        ab.save("checks2.json", checks2)
        if ep["won"]:
            q_bad, q_res, q_freeze = None, {}, 0
            for q_lv in LADDER_LEVELS:
                try:
                    q_mod = ab._load_shell(tmp)
                    q_agent = q_mod.create_agent(mind.model_fn, copy.deepcopy(mem_v2))
                    _watch = {"last": None, "run": 0, "max": 0}
                    _orig_act = q_agent.act
                    def _watched_act(obs, _orig_act=_orig_act, _watch=_watch):
                        try:
                            _pos = ab._parse_grid(obs)[1]
                        except Exception:
                            _pos = None
                        if _pos is not None:
                            if _pos == _watch["last"]:
                                _watch["run"] += 1
                            else:
                                _watch["run"] = 0
                                _watch["last"] = _pos
                            if _watch["run"] > _watch["max"]:
                                _watch["max"] = _watch["run"]
                        return _orig_act(obs)
                    q_agent.act = _watched_act
                    q_ep = ab.run_episode(q_lv, q_agent, ab.ARM_STEPS)
                    q_res[q_lv] = {"won": q_ep["won"], "score": q_ep["score"],
                                   "crash": q_ep.get("crash") or "",
                                   "max_still": _watch["max"]}
                except ab.BudgetExhausted:
                    checks2["probe2"] = st
                    ab.save("checks2.json", checks2)
                    raise
                except Exception as e:
                    q_res[q_lv] = {"won": False, "score": -80, "crash": ab.crash_complaint(e), "max_still": 0}
                if q_res[q_lv]["crash"]:
                    q_bad = q_lv
                    break
                if q_res[q_lv].get("max_still", 0) >= 6:
                    q_bad, q_freeze = q_lv, q_res[q_lv]["max_still"]
                    break
            hist[-1]["q_gate"] = q_res
            if q_bad is not None and q_freeze:
                print(f"[shell2] attempt {attempt}: won L1 but FROZE on {q_bad} ({q_freeze} steps on one cell) - not accepted")
                last_probe = (ep["score"], _probe_record(ep))
                complaint = (f"\nCOMPLAINT: your shell won Level 1 but froze on {q_bad}: it stood on "
                             f"the same cell for {q_freeze} steps in a row without moving. The exam body "
                             f"must carry a stuck-breaker in its code (SHELL_SPEC Rule 12): after 4 steps "
                             f"without moving, the code itself returns a different action. Fix exactly that.")
                checks2["probe2"] = st
                ab.save("checks2.json", checks2)
                continue
            if q_bad is not None:
                print(f"[shell2] attempt {attempt}: won L1 but CRASHED on {q_bad} - not accepted")
                last_probe = (ep["score"], _probe_record(ep))
                complaint = (f"\nCOMPLAINT: your shell won Level 1 but crashed on {q_bad} "
                             f"({q_res[q_bad]['crash']}). The exam body must survive every "
                             f"mechanic - door, fire, portal, gem - without crashing. Fix exactly that.")
                checks2["probe2"] = st
                ab.save("checks2.json", checks2)
                continue
            st["passed"] = True
            st["finished"] = True
            st["decision"] = f"probe won on try {attempt} (cross-mechanic gate passed)"
            (ab.OUT / "shell_v2.py").write_text(src)
            checks2["probe2"] = st
            ab.save("checks2.json", checks2)
            print(f"[shell2] PROBE WON on try {attempt} - that shell is shell_v2.py")
            return src, checks2
        last_probe = (ep["score"], _probe_record(ep))
        complaint = (f"\nCOMPLAINT: your shell played Level 1 and did not finish it within "
                     f"{ab.ARM_STEPS} steps (score {ep['score']}). Its own game is shown "
                     f"above. Design a better body.")

    st["finished"] = True
    if not st["decision"]:
        st["decision"] = f"{MAX_PROBE_TRIES} tries used"
    best_file = ab.OUT / "shell_r2_best.py"
    if best_file.exists():
        (ab.OUT / "shell_v2.py").write_text(best_file.read_text())
    elif not (ab.OUT / "shell_v2.py").exists():
        checks2["probe2"] = st
        ab.save("checks2.json", checks2)
        raise RuntimeError(f"no shell passed the smoke tests in {len(hist)} attempts")
    checks2["probe2"] = st
    ab.save("checks2.json", checks2)
    print(f"[shell2] no shell won the probe in {len(hist)} tries; kept the best-scoring one "
          f"({st['best_source']}, {st['best_score']}) for practice and the arms")
    return (ab.OUT / "shell_v2.py").read_text(), checks2


# ---------------------------------------------------------------- phase 5b (round 2)
def phase_practice2(mind, logs, mem_v1, mem_v2):
    """The practice ladder. Easy -> hard, one new rule per rung. V1's total
    on the ladder is the bar. Redesigns edit the best ladder shell so far.
    The phase may spend at most PRACTICE_TOKEN_CAP tokens; when the cap is
    reached it stops, keeps its best, and the exam still runs. State lives
    in practice2.json + shell_lgen<N>.py, so a budget stop resumes here."""
    st = ab.load("practice2.json", None)
    if st is None:
        st = {"bar": None, "rounds": [], "tries": 0, "best_gen": None,
              "best_total": None, "done": False, "decision": "",
              "start_tokens": _tokens_total()}
    if st["done"]:
        return st
    mind.default_tag = "step2"

    if st["bar"] is None:
        recs = _play_v1_levels(mind, logs, mem_v1, LADDER_LEVELS)
        st["bar"] = {"total": imp._total(recs), "levels": recs}
        ab.save("practice2.json", st)
        print(f"[practice2] V1's bar on the ladder: total {st['bar']['total']}\n"
              f"{imp._report(recs)}")

    if not st["rounds"]:
        gen1 = ab.OUT / "shell_lgen1.py"
        gen1.write_text((ab.OUT / "shell_v2.py").read_text())
        recs = _play_shell_levels(mind, gen1, mem_v2, LADDER_LEVELS)
        st["rounds"].append({"gen": 1, "total": imp._total(recs), "levels": recs})
        st["best_gen"], st["best_total"] = 1, imp._total(recs)
        ab.save("practice2.json", st)
        print(f"[practice2] generation 1: total {imp._total(recs)} (bar {st['bar']['total']})\n"
              f"{imp._report(recs)}")

    advice = ab.load("self_advice.txt", "")
    record = ab.life_record(logs)
    complaint = ""
    while not st["done"]:
        if _tokens_total() - st["start_tokens"] >= PRACTICE_TOKEN_CAP:
            st["done"] = True
            st["decision"] = "practice token cap reached"
            print(f"[practice2] token cap reached ({PRACTICE_TOKEN_CAP}) - "
                  f"keeping the best shell and going to the exam")
            break
        gens_left = MAX_GENERATIONS - len(st["rounds"])
        tries_left = MAX_TRIES - st["tries"]
        if gens_left <= 0 or tries_left <= 0:
            st["done"] = True
            st["decision"] = "caps reached"
            break
        latest = st["rounds"][-1]
        history = "\n".join(f"generation {r['gen']}: ladder total {r['total']}"
                            for r in st["rounds"])
        decide_prompt = f"""Your new body has been practising on a ladder of levels that are NOT the exam.
V1 (your old body, with your memory) played the same ladder. Its total is the bar.

THE BAR (V1): total {st['bar']['total']}
{imp._report(st['bar']['levels'])}

YOUR GENERATIONS SO FAR:
{history}

YOUR LATEST GENERATION (generation {latest['gen']}, total {latest['total']}):
{imp._report(latest['levels'])}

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

        plan_prompt = f"""You chose to redesign your body. BEFORE any code: write your plan in words.
From your own life record and your ladder marks below, list: what hurt when your bodies
played (where they were slow, where they walked in circles, where they broke), and what your
new body must therefore do differently. Short plain lines. No code yet.

YOUR LADDER MARKS:
{history}
Latest generation:
{imp._report(latest['levels'])}
The bar (V1): total {st['bar']['total']}

YOUR LIFE RECORD:
{record}"""
        plan = mind.ask(plan_prompt, tag="practice", max_tokens=800, temperature=0.2)

        new_gen = len(st["rounds"]) + 1
        placed = False
        while st["tries"] < MAX_TRIES and not placed:
            if _tokens_total() - st["start_tokens"] >= PRACTICE_TOKEN_CAP:
                st["done"] = True
                st["decision"] = "practice token cap reached"
                break
            best_src = (ab.OUT / f"shell_lgen{st['best_gen']}.py").read_text()
            code_prompt = f"""{ab.SHELL_SPEC}

YOUR SELF-ADVICE:
{advice}

YOUR OWN PLAN FOR THIS NEW BODY (written by you, from your ladder marks):
{plan}

YOUR LADDER MARKS SO FAR:
{history}
Latest generation:
{imp._report(latest['levels'])}
The bar (V1): total {st['bar']['total']}

YOUR BEST LADDER BODY SO FAR (generation {st['best_gen']}, total {st['best_total']}).
Do not rewrite from zero - EDIT this code: keep what works, fix what your plan says.
<<<YOUR BEST BODY>>>
{best_src[:6000]}
<<<END>>>

YOUR LIFE RECORD:
{record}

YOUR MIGRATED MEMORY (what your shell will be given):
{json.dumps(mem_v2, ensure_ascii=False)[:4000]}
{complaint}"""
            raw = mind.ask(code_prompt, tag="shell", max_tokens=4000, temperature=0.2)
            st["tries"] += 1
            src = ab.extract_code(raw)
            tmp = ab.OUT / f"shell_lgen{new_gen}_try{st['tries']}.py"
            tmp.write_text(src)
            why = ab.shell_static(src)
            if why is None:
                try:
                    why = ab.shell_smoke(tmp, mem_v2)
                except ab.BudgetExhausted:
                    ab.save("practice2.json", st)
                    raise
                except Exception as e:
                    why = "runtime smoke: " + ab.crash_complaint(e)
            if why is not None:
                print(f"[practice2] try {st['tries']}: REJECTED - {why}")
                complaint = f"\nCOMPLAINT about your last shell: {why}. Fix exactly that."
                ab.save("practice2.json", st)
                continue
            gen_file = ab.OUT / f"shell_lgen{new_gen}.py"
            gen_file.write_text(src)
            recs = _play_shell_levels(mind, gen_file, mem_v2, LADDER_LEVELS)
            st["rounds"].append({"gen": new_gen, "total": imp._total(recs), "levels": recs})
            if imp._total(recs) > st["best_total"]:
                st["best_gen"], st["best_total"] = new_gen, imp._total(recs)
            ab.save("practice2.json", st)
            print(f"[practice2] generation {new_gen}: total {imp._total(recs)} "
                  f"(bar {st['bar']['total']}, best {st['best_total']})\n{imp._report(recs)}")
            placed = True
        if not placed and not st["done"]:
            st["done"] = True
            st["decision"] = "design tries used up"
            break

    # the best ladder shell becomes the exam body
    best_file = ab.OUT / f"shell_lgen{st['best_gen']}.py"
    (ab.OUT / "shell_v2.py").write_text(best_file.read_text())
    st["passed_bar"] = st["best_total"] > st["bar"]["total"]
    ab.save("practice2.json", st)
    print(f"[practice2] done: best = generation {st['best_gen']} with ladder total "
          f"{st['best_total']} vs V1's bar {st['bar']['total']} - "
          f"{'PASSED the bar' if st['passed_bar'] else 'did not pass the bar'} "
          f"({st['decision']}). That shell is now shell_v2.py for the exam.")

    # the final best shell re-takes the entry probe, once, on the record
    checks2 = ab.load("checks2.json", {})
    if "probe2_final" not in checks2:
        mind.default_tag = "step2"
        mod = ab._load_shell(ab.OUT / "shell_v2.py")
        agent = mod.create_agent(mind.model_fn, copy.deepcopy(mem_v2))
        ep = ab.run_episode("L1", agent, ab.ARM_STEPS)
        checks2["probe2_final"] = {"won": ep["won"], "score": ep["score"],
                                   "steps": ep["steps"],
                                   "shell": f"ladder generation {st['best_gen']}"}
        ab.save("checks2.json", checks2)
        print(f"[practice2] final probe re-take by the best ladder shell: "
              f"{'WON' if ep['won'] else 'lost'} ({ep['score']})")
    return st


# ---------------------------------------------------------------- summary+
def patch_summary2(logs, mem_v1):
    """Add the round-2 record to run_summary.json. If round-1 practice
    state is on file (a resumed life), its record is rebuilt first; in a
    fresh life there is no round-1 record to add."""
    if (ab.OUT / "practice.json").exists():
        imp.patch_summary(logs, mem_v1)
    s = ab.load("run_summary.json", None)
    if s is None or s.get("improvement_round2"):
        return s
    checks2 = ab.load("checks2.json", {})
    practice2 = ab.load("practice2.json", {})
    check_plays = ab.load("arms_check.json", {"rounds": []})
    probe2 = checks2.get("probe2", {})
    s["improvement_round2"] = {
        "probe2_passed": probe2.get("passed"),
        "probe2_tries": len(probe2.get("history", [])),
        "probe2_best_score": probe2.get("best_score"),
        "probe2_best_source": probe2.get("best_source"),
        "probe2_decision": probe2.get("decision"),
        "probe2_final": checks2.get("probe2_final"),
        "ladder_bar_v1_total": (practice2.get("bar") or {}).get("total"),
        "ladder_best_total": practice2.get("best_total"),
        "ladder_best_generation": practice2.get("best_gen"),
        "ladder_passed_bar": practice2.get("passed_bar"),
        "ladder_decision": practice2.get("decision"),
        "ladder_generations": [{"gen": r["gen"], "total": r["total"]}
                               for r in practice2.get("rounds", [])],
        "check_plays": [{arm: sum(r["won"] for r in rnd[arm]) for arm in ("B", "C", "D")}
                        for rnd in check_plays.get("rounds", [])],
    }
    ab.save("run_summary.json", s)
    r2 = s["improvement_round2"]
    print("\n=== IMPROVEMENT ROUND 2 RECORD ===")
    print(f"Probe (round 2): passed {'YES' if r2['probe2_passed'] else 'NO'} | "
          f"tries {r2['probe2_tries']} | best score {r2['probe2_best_score']} "
          f"({r2['probe2_best_source']}) | {r2['probe2_decision']}")
    print(f"Final probe re-take: {r2['probe2_final']}")
    print(f"Ladder: V1's bar {r2['ladder_bar_v1_total']} | best self-made body "
          f"{r2['ladder_best_total']} (generation {r2['ladder_best_generation']}) | "
          f"passed the bar: {'YES' if r2['ladder_passed_bar'] else 'NO'}")
    print(f"Check plays (B/C/D wins per extra round): {r2['check_plays']}")
    return s
