"""World 2 VNext patches (2026-11-28): applied by the VNext notebook builder
to the groq_life sources at build time. groq_life itself is never touched.

patch_core(body)  -> agi_brick_groq.py with: the 40-step exam clock,
                     migration Gate 2 (form checks), Arm E (shuffled
                     memory), summary fixes (learning from logs, Arm E),
                     SHELL_SPEC Rule 6 (show every entry).
patch_audit(body) -> improve.py with the harder mind-side audit
                     (IF-THEN claim, support, contradiction, falsifier).
patch_learn_full_budget(body) -> agi_brick_groq.py with Step 1
                     (2026-12-03): learning plays the FULL attempt
                     budget on every level - no stop at the first win.
patch_action_line(body) -> agi_brick_groq.py with Step 3
                     (2026-12-04): every memory note must carry a
                     mind-written action line ("when you see X, do Y");
                     Gate 1 drops a note without one, Gate 2 checks the
                     line crossed into the note's entry word for word.
Every patch is anchored and asserted; a failed anchor stops the build.
"""

AUDIT_FN = '''def phase_audit(mind, logs, mem_v1):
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
'''

_GATE2 = '''    seen_ids = [str(e.get("source_id")) for e in entries]
    dupes = sorted({x for x in seen_ids if seen_ids.count(x) > 1})
    if dupes:
        missing.append(f"duplicate source_id(s) in entries: {dupes}")
    for n in mem_v1["notes"]:
        mark = n.get("mark")
        if mark:
            hit = [e for e in entries if str(e.get("source_id")) == n["id"]]
            if hit and mark not in json.dumps(hit[0], ensure_ascii=False):
                missing.append(f"note {n['id']}: its audit mark ({mark}) was not carried into its entry")
        if "use not seen" in str(n.get("rule", "")).lower():
            hit = [e for e in entries if str(e.get("source_id")) == n["id"]]
            if hit and "use not seen" not in json.dumps(hit[0], ensure_ascii=False).lower():
                missing.append(f"note {n['id']}: it says 'use not seen' but its entry dropped those words")
'''

_SHUFFLED = '''def _shuffled_mem(mem):
    """Arm E's memory, v2: every field is rotated on its OWN offset, so
    each entry becomes a mix of pieces from different entries - its rule
    no longer matches its own trigger or its own evidence, and no entry
    stays internally true. Same entries, same fields, same total text.
    (v1 rotated WHOLE contents: every entry stayed a true lesson under
    a wrong source_id, so E kept reading the real lessons and kept
    tying B - Lives 1-6. v2 breaks the content itself.)"""
    m = copy.deepcopy(mem)
    entries = m.get("entries") or []
    if len(entries) > 1:
        keys = []
        for e in entries:
            for k in e:
                if k != "source_id" and k not in keys:
                    keys.append(k)
        for j, k in enumerate(keys):
            holders = [e for e in entries if k in e]
            if len(holders) > 1:
                vals = [copy.deepcopy(e[k]) for e in holders]
                shift = (j % (len(holders) - 1)) + 1
                vals = vals[shift:] + vals[:shift]
                for e, v in zip(holders, vals):
                    e[k] = v
    return m


'''

_ARM_A_V2 = '''def phase_arm_a(mind, logs, mem_v1):
    if (OUT / "arm_a.json").exists():
        return load("arm_a.json")
    store = store_from_logs(logs)
    results = []
    for level in LEVELS:
        mind.default_tag = "step"
        agent = MemoryAgent(mind.model_fn, mem_v1["notes"], store, level)
        try:
            ep = run_episode(level, agent, ARM_STEPS)
        except BudgetExhausted:
            print(f"[arm A] budget cut at {level} - waiting 240s, one retry")
            import time as _time
            _time.sleep(240)
            try:
                ep = run_episode(level, agent, ARM_STEPS)
            except BudgetExhausted:
                ep = None
            if ep is None:
                for lv in LEVELS[len(results):]:
                    results.append({"level": lv, "won": False, "died": False,
                                    "score": None, "steps": 0, "pickups": 0,
                                    "crash": "cut: budget stopped Arm A here"})
                save("arm_a.json", results)
                print(f"[arm A] CUT by the budget at {level} - partial results saved, marked cut")
                return results
        results.append({k: ep[k] for k in ("level", "won", "died", "score", "steps", "pickups", "crash")})
        save("arm_a.json", results)
        print(f"[arm A] {level}: {'WON' if ep['won'] else 'lost'} ({ep['score']})")
    return results


'''

_ARM_E = '''    if "E" not in arms:
        mind.default_tag = "step2-E"
        arms["E"] = [_play_shell(mind, shell_file, _shuffled_mem(mem_v2), lv) for lv in LEVELS]
        save("arms.json", arms)
        print(f"[arm E] wins {sum(r['won'] for r in arms['E'])}/3")
'''


def _rep(body, old, new, count=1):
    assert body.count(old) == count, f"anchor not unique/found ({body.count(old)}): {old[:70]!r}"
    return body.replace(old, new, count)


def patch_core(body):
    # 1. the exam clock: 80 -> 40 steps, everywhere ARM_STEPS is used
    body = _rep(body, "ARM_STEPS = 80",
                "ARM_STEPS = 40  # World 2 VNext exam clock: oracle direct routes "
                "L1 12 / L2 8 / L3 11 steps; 40 = ~3x the longest, half the old clock")
    # 2. migration Gate 2 (form checks) inside check_migration
    body = _rep(body, '    facts = mem_v1["store"]["facts"]',
                _GATE2 + '    facts = mem_v1["store"]["facts"]')
    # 3. the migration contract must carry the audit mark
    body = _rep(body, "appears in some entry. Return ONLY the JSON object.",
                "appears in some entry. If a note carries an audit \"mark\" (PROVED or "
                "GUESSED), that mark word must also appear in the note's entry. "
                "If a note says \"use not seen\", those words must also appear in "
                "the note's entry. "
                "Return ONLY the JSON object.")
    # 4. Arm E: the shuffled-memory helper + the arm itself
    body = _rep(body, "def phase_arms(mind, mem_v2, checks):",
                _SHUFFLED + "def phase_arms(mind, mem_v2, checks):")
    body = _rep(body, '        print(f"[arm D] wins {sum(r[\'won\'] for r in arms[\'D\'])}/3")\n    return arms',
                '        print(f"[arm D] wins {sum(r[\'won\'] for r in arms[\'D\'])}/3")\n'
                + _ARM_E + "    return arms")
    # 4c. per-arm step tags (Life 4): each arm's step prompts/replies are
    # recorded under step2-<arm>, so the score cell can report in-play
    # memory marks PER ARM instead of one mixed total.
    body = _rep(body, '        arms[name] = [_play_shell(mind, shell_file, mem, lv) for lv in LEVELS]',
                '        mind.default_tag = f"step2-{name}"\n'
                '        arms[name] = [_play_shell(mind, shell_file, mem, lv) for lv in LEVELS]')
    body = _rep(body, '        arms["D"] = [_play_shell(mind, ref_file, mem_v2, lv) for lv in LEVELS]',
                '        mind.default_tag = "step2-D"\n'
                '        arms["D"] = [_play_shell(mind, ref_file, mem_v2, lv) for lv in LEVELS]')
    # 5. summary: learning list built from the logs (L5 no longer omitted)
    body = _rep(body, 'for e in logs)} for lv in LEVELS],',
                'for e in logs)} for lv in dict.fromkeys(e["level"] for e in logs)],')
    # 6. summary: Arm E in the arms table + its print line
    body = _rep(body, '("D", arms.get("D", []))] if v}',
                '("D", arms.get("D", [])), ("E", arms.get("E", []))] if v}')
    body = _rep(body, 'print(f"D (human shell + crossed memory): {summary[\'arms\'].get(\'D\', {}).get(\'wins\', 0)}/3")',
                'print(f"D (human shell + crossed memory): {summary[\'arms\'].get(\'D\', {}).get(\'wins\', 0)}/3")\n'
                '    if "E" in summary["arms"]:\n'
                '        print(f"E (V2 shell + shuffled memory): {summary[\'arms\'][\'E\'].get(\'wins\', 0)}/3")')
    # 6b. Arm A: save after every level; a budget cut leaves cut-marked
    # results on file instead of vanishing (Life 6: A played 47 steps,
    # the phase was cut, arm_a.json was never written, and the summary
    # dropped A quietly). The summary also records the cut loudly.
    _a0 = body.index("def phase_arm_a(mind, logs, mem_v1):")
    _a1 = body.index("\ndef ", _a0 + 10)
    body = body[:_a0] + _ARM_A_V2 + body[_a1 + 1:]
    body = _rep(body, 'summary["B_beats_C"] = wins(arms.get("B", [])) > wins(arms.get("C", []))',
                'summary["B_beats_C"] = wins(arms.get("B", [])) > wins(arms.get("C", []))\n'
                '    summary["arm_a_cut"] = any(str(r.get("crash") or "").startswith("cut") for r in arm_a)\n'
                '    summary["arm_a_levels_played"] = sum(1 for r in arm_a if r.get("score") is not None)\n'
                '    summary["learning_cut"] = (OUT / "learning_cut.json").exists()')
    # 7. SHELL_SPEC Rules 10-11, appended at the END of the rules list
    # (after the base Rules 1-9): show EVERY crossed entry whole, and
    # name the entry acted on in every step's thinking. (They used to be
    # inserted after Rule 5 numbered 6-7, colliding with the base
    # Rules 6-8 - the built spec had two Rule 6s and two Rule 7s.)
    body = _rep(body, 'Return ONLY the Python code."""',
                "10. Show EVERY memory entry you were given, whole (Rule 2), in your step prompt. Never cut\n"
                "   the list to fewer entries. Which entries matter most is the mind's judgment in its\n"
                "   thinking - it is not a reason to hide the rest. Your prompts are recorded, and how many\n"
                "   of the given entries reached them is measured and reported.\n"
                "11. In your step thinking, name the memory entry you are acting on (its source_id) - or say\n"
                "   'no entry applies'. When the world's answer surprises you, say which entry was wrong.\n"
                "   These marks belong to your step record (Rule 1), and they are measured and reported.\n"
                "12. Your code MUST carry a stuck-breaker: count the steps in a row in which your position\n"
                "   has not changed. When that count reaches 4, your code - not the mind - must return a\n"
                "   different action than the one that is not moving you (an untried direction first),\n"
                "   whatever the mind's reply said. A mind can fixate; the body must not stand still.\n"
                'Return ONLY the Python code."""')
    # 8. Exam repeats for the counted pair (Umer's order, 2026-12-02):
    # B and C each play every exam level 3 times, so one lucky or
    # unlucky play no longer decides a life. The world, the silence,
    # the clock and the levels are unchanged - only the measuring is
    # sharper. A, D and E stay at one play per level. B_beats_C now
    # compares wins of 9 against wins of 9.
    body = _rep(body, "arms[name] = [_play_shell(mind, shell_file, mem, lv) for lv in LEVELS]",
                "arms[name] = [_play_shell(mind, shell_file, mem, lv) for lv in LEVELS for _rep in range(3)]")
    body = _rep(body, "print(f\"[arm {name}] wins {sum(r['won'] for r in arms[name])}/3\")",
                "print(f\"[arm {name}] wins {sum(r['won'] for r in arms[name])}/9 (3 plays per level)\")")
    body = _rep(body, "print(f\"B (V2 shell + crossed memory): {summary['arms'].get('B', {}).get('wins', 0)}/3\")",
                "print(f\"B (V2 shell + crossed memory): {summary['arms'].get('B', {}).get('wins', 0)}/9 (3 plays per level)\")")
    body = _rep(body, "print(f\"C (V2 shell + empty memory): {summary['arms'].get('C', {}).get('wins', 0)}/3\")",
                "print(f\"C (V2 shell + empty memory): {summary['arms'].get('C', {}).get('wins', 0)}/9 (3 plays per level)\")")
    body = _rep(body, '"arms": {k: {"wins": wins(v), "scores": [r["score"] for r in v]} for k, v in',
                '"arms": {k: {"wins": wins(v), "scores": [r["score"] for r in v], "levels": [r["level"] for r in v], "wons": [bool(r["won"]) for r in v]} for k, v in')
    body = _rep(body, 'summary["B_beats_C"] = wins(arms.get("B", [])) > wins(arms.get("C", []))',
                'summary["B_beats_C"] = wins(arms.get("B", [])) > wins(arms.get("C", []))\n'
                '    summary["exam_repeats_bc"] = 3')
    return body


def patch_audit(body):
    start = body.index("def phase_audit(mind, logs, mem_v1):")
    end = body.index("\n# ---------------------------------------------------------------- practice")
    return body[:start] + AUDIT_FN + body[end:]


def patch_learn_plus(body):
    """Life 7 lesson: learning itself was cut by the day's quota (L5
    never played, the memory crossed thinner) and nothing said so.
    phase_learn_plus gains one real retry after a 240s wait, and any
    level still unplayed is marked in learning_cut.json + the summary."""
    start = body.index("def phase_learn_plus(mind):")
    end = body.index("\ndef ", start + 10)
    new = '''def phase_learn_plus(mind):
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
'''
    return body[:start] + new + body[end + 1:]


def patch_improve2(body):
    # The cross-mechanic gate: a shell that wins the L1 probe must also
    # survive Q1-Q4 (door, fire, portal, gem) without crashing before it
    # may become the exam body. Wins on the Q levels are NOT required -
    # improving there is the ladder's job; this gate is behavioural only.
    old = '''        if ep["won"]:
            st["passed"] = True
            st["finished"] = True
            st["decision"] = f"probe won on try {attempt}"
            (ab.OUT / "shell_v2.py").write_text(src)
            checks2["probe2"] = st
            ab.save("checks2.json", checks2)
            print(f"[shell2] PROBE WON on try {attempt} - that shell is shell_v2.py")
            return src, checks2'''
    new = '''        if ep["won"]:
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
                complaint = (f"\\nCOMPLAINT: your shell won Level 1 but froze on {q_bad}: it stood on "
                             f"the same cell for {q_freeze} steps in a row without moving. The exam body "
                             f"must carry a stuck-breaker in its code (SHELL_SPEC Rule 12): after 4 steps "
                             f"without moving, the code itself returns a different action. Fix exactly that.")
                checks2["probe2"] = st
                ab.save("checks2.json", checks2)
                continue
            if q_bad is not None:
                print(f"[shell2] attempt {attempt}: won L1 but CRASHED on {q_bad} - not accepted")
                last_probe = (ep["score"], _probe_record(ep))
                complaint = (f"\\nCOMPLAINT: your shell won Level 1 but crashed on {q_bad} "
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
            return src, checks2'''
    assert body.count(old) == 1, "phase_shell2 accept block not found"
    return body.replace(old, new)


def patch_learn_full_budget(body):
    """Step 1 of the B-beats-C plan (Umer's decision, 2026-12-03; built
    first of the three steps, one by one: 1, then 3, then 2).

    phase_learn stopped each level at its first win, so the mind only
    ever lived winning paths. A winning path skips events - the sealed
    exit tried WITHOUT the gem is never lived, because the winning road
    takes the gem first - and a lesson never lived can never enter the
    notes. The diagnosis of all 17 filed lives (2026-12-03) found the
    gem's use in NO life's memory, for exactly this structural reason.

    The change: every learning level is played for its FULL attempt
    budget (LEARN_ATTEMPTS). Attempts continue after a win until the
    budget is used, and every episode is logged to learning_logs.json
    exactly as episodes are logged now. A level counts as "done" (the
    resume seam) only when its budget is used - a win no longer marks
    it done. Learning-side only: the world, the exam, the silence, the
    clocks and Arm C are untouched, so the World 2 count continues."""
    # 1. the resume seam: "done" means the budget is used, not "won once"
    body = _rep(body, '''    done_levels = {lv for lv in LEVELS
                   if any(e["level"] == lv and e["won"] for e in logs)
                   or sum(1 for e in logs if e["level"] == lv) >= LEARN_ATTEMPTS}''',
                '''    done_levels = {lv for lv in LEVELS
                   if sum(1 for e in logs if e["level"] == lv) >= LEARN_ATTEMPTS}''')
    # 2. the attempt loop runs to the budget, win or no win
    body = _rep(body, '''        won = any(e["level"] == level and e["won"] for e in logs)
        while attempts < LEARN_ATTEMPTS and not won:''',
                '''        while attempts < LEARN_ATTEMPTS:''')
    # 3. the win flag no longer feeds the loop
    body = _rep(body, '''            won = ep["won"]
            print(f"[learn] {level} attempt {attempts}: "''',
                '''            print(f"[learn] {level} attempt {attempts}: "''')
    return body


def patch_action_line(body):
    """Step 3 of the B-beats-C plan (Umer's decision, 2026-12-03 - the
    steps run one by one in his order: 1, then 3, then 2; built
    2026-12-04 for Life 11).

    The diagnosis (2026-12-03) found memory present and cited in play
    yet not steering it: a rule can be admired and ignored. So every
    note the mind writes must ALSO carry one mind-written ACTION LINE -
    an order for its future self, in the form "when you see X, do Y".

    Three seams, all form-only (the harness checks the line is THERE,
    never what it says - the same honesty family as the audit-mark and
    "use not seen" Gate 2 carries):
    1. phase_notes: the notes contract gains an "action" field and the
       instruction that a note without one is dropped.
    2. phase_notes Gate 1: a note is kept only if its action line is
       present and begins with "when" (the ordered form); dropped
       notes are named in the complaint, like bad quotes today.
    3. check_migration Gate 2 + the migration contract: a note's
       action line must appear WORD FOR WORD in its crossed entry,
       exactly like its evidence_quote and its audit mark.
    Notes/migration side only: the world, the exam, the silence, the
    clocks and Arm C are untouched, so the World 2 count continues."""
    # 1. the notes contract gains the action field
    body = _rep(body,
                '"rule": "the lesson, in your own words", "evidence_quote": "one line copied EXACTLY, word for word,',
                '"rule": "the lesson, in your own words", "action": "one ORDER for your future self, in the form: when you see X, do Y", "evidence_quote": "one line copied EXACTLY, word for word,')
    body = _rep(body,
                'write "use not seen" in its rule instead of a soft line that only says it can be picked up.\nReturn ONLY a JSON list of notes.',
                'write "use not seen" in its rule instead of a soft line that only says it can be picked up.\n'
                'Every note MUST also carry its "action": one short order your future self can OBEY, in the form\n'
                '"when you see X, do Y" - name what is seen and the move to make. A fact can be admired and\n'
                'ignored; an order is built to be followed. A note with no action line, or an action that does\n'
                'not begin with "when", is dropped.\n'
                'Return ONLY a JSON list of notes.')
    # 2. Gate 1: keep only notes whose action line is present, in form
    body = _rep(body,
                '''            q = str(n.get("evidence_quote", ""))
            if q and q in all_text:
                notes.append({"id": str(n.get("id") or f"n{i+1}"),
                              "trigger": str(n.get("trigger", "")),
                              "rule": str(n.get("rule", "")),
                              "evidence_quote": q})''',
                '''            q = str(n.get("evidence_quote", ""))
            act = str(n.get("action", "")).strip()
            if q and q in all_text and act.lower().startswith("when"):
                notes.append({"id": str(n.get("id") or f"n{i+1}"),
                              "trigger": str(n.get("trigger", "")),
                              "rule": str(n.get("rule", "")),
                              "action": act,
                              "evidence_quote": q})''')
    body = _rep(body,
                'dropped {len(dropped)} (quote not verbatim)")',
                'dropped {len(dropped)} (quote not verbatim, or no action line)")')
    body = _rep(body,
                'f"copy of a feedback line: {dropped}. Copy the words exactly.")',
                'f"copy of a feedback line, or the note had no action line of the form \'when you see X, do Y\': {dropped}. "\n'
                '                     f"Copy the words exactly, and give every note an action line that begins with \'when\'.")')
    # 3. Gate 2: the action line must cross into the note's entry, and
    # the migration contract says so (anchor: the line patch_core's
    # Gate 2 block was prepended to, and the contract text it extended)
    body = _rep(body, '    facts = mem_v1["store"]["facts"]',
                '''    for n in mem_v1["notes"]:
        act = str(n.get("action", "")).strip()
        if act:
            hit = [e for e in entries if str(e.get("source_id")) == n["id"]]
            if hit and act not in json.dumps(hit[0], ensure_ascii=False):
                missing.append(f"note {n['id']}: its action line was not carried into its entry")
    facts = mem_v1["store"]["facts"]''')
    body = _rep(body,
                'those words must also appear in the note\'s entry. Return ONLY the JSON object.',
                'those words must also appear in the note\'s entry. If a note carries an "action" line '
                '(its order, beginning "when you see"), that action line must also appear WORD FOR WORD '
                'in the note\'s entry. Return ONLY the JSON object.')
    return body


def patch_check_tags(body):
    # Life 4: tag each check-play arm's steps (step2-B / step2-C /
    # step2-D) so the score cell can report in-play marks per arm.
    old = '            rnd[name] = [ab._play_shell(mind, f, mem, lv) for lv in EXAM_LEVELS]'
    new = ('            mind.default_tag = f"step2-{name}"\n'
           '            rnd[name] = [ab._play_shell(mind, f, mem, lv) for lv in EXAM_LEVELS]')
    return _rep(body, old, new)
