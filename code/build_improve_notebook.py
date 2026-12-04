"""Build AGI_Brick_Life_IMPROVED_on_Kaggle.ipynb from the EXPLAINED notebook.

Kept exactly as they are (Umer's order, 2026-11-24): the visual board and
the divided sections. The base life is untouched - the same 8 writefiles,
byte for byte. Added on top:
- a 9th writefile: improve.py (the improvement round),
- Phase 1 learns on L1, L2, L3 + L5 (the gem rule is earned on L5),
- Phase 2b: the mind audits its own notes (PROVED / GUESSED),
- Phase 5b: the practice league (bar, marks, keep-the-best, generations,
  the mind decides REDESIGN or EXAM),
- Phase 6g: check plays (B, C, D play the exam 2 more times),
- Phase 7 also writes the improvement record; EXPORT includes improve.py.
"""
import copy as _copy
import json
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "AGI_Brick_Life_PHASES_EXPLAINED.ipynb"
DST = HERE / "AGI_Brick_Life_IMPROVED_on_Kaggle.ipynb"
IMPROVE_SRC = (HERE / "groq_life" / "improve.py").read_text()

nb = json.loads(SRC.read_text())
cells = nb["cells"]

_md_template = next(c for c in cells if c["cell_type"] == "markdown")
_code_template = next(c for c in cells if c["cell_type"] == "code")


def md(text):
    c = _copy.deepcopy(_md_template)
    c["source"] = text
    return c


def code(text):
    c = _copy.deepcopy(_code_template)
    c["source"] = text
    c["outputs"] = []
    c["execution_count"] = None
    return c


def src_of(c):
    s = c["source"]
    return s if isinstance(s, str) else "".join(s)


TITLE = """# AGI Brick — the IMPROVEMENT life, in PHASES — EXPLAINED edition

**The same life you ran before — plus the improvement round you approved on 24 Nov 2026.** The base life code is untouched (the same 8 files, byte for byte). One new file, `improve.py`, sits on top and adds five things:

1. **Truer learning** — V1 also lives **L5**, where the gem is NOT on the path and the exit is sealed. The gem rule must be earned, not guessed.
2. **The mind checks its own notes** — after Phase 2, the mind marks each of its notes **PROVED** or **GUESSED**, in its own words.
3. **Practice before the exam** — V2 plays new practice levels (never the exam levels) and gets full marks: score, steps, circles, crash line.
4. **Keep only the better one** — a new version of V2 stays only if its practice marks beat the best so far. V1's practice marks are the bar. The **mind itself** decides: REDESIGN or EXAM. At most 5 generations and 10 design tries — fixed before the run.
5. **Check plays** — after the exam, arms B, C and D play the exam levels 2 more times, and every play is reported.

**How to read this notebook:** before each code cell there is a short grey box. In **Phase 3** and **Phase 6** the loading lines are written openly inside the cells themselves — nothing hides inside a function call.

**The whole journey on one line:**
Step 1 keys → Step 2 install → Step 3 the code files are written → Step 4 the board → Step 5 Setup loads **the mind** → Phase 1 V1 learns (L1, L2, L3, L5) → Phase 2 V1 writes its memory → **Phase 2b the mind checks its own notes** → Phase 3 Arm A (V1 + its memory) → Phase 4 the memory **crosses** → Phase 5 the mind **writes V2** → **Phase 5b the practice league** → Phase 6 the exam (ablation + B / C / D) → **Phase 6g check plays** → Phase 7 the score → EXPORT the zip."""

PHASE1_BOX = """## PHASE 1 — Learning: V1 lives the world
- **WHAT LOADS:** **V1's body** — the `MemoryAgent` from `memory_agent.py`, with an **empty** memory store. It knows nothing yet.
- **WHAT HAPPENS:** V1 plays L1, L2, L3 — and now also **L5**. On L5 the gem is NOT on the main path and the exit is **sealed**: V1 can reach the exit, be turned away by the gem-shaped lock, and must learn the true gem rule by living it. It may die (the fire on L2 is the famous one) and retry. Every step — what it saw, what it did, what the world answered — is recorded.
- **SAVED:** `learning_logs.json` — the life record. Everything later is built from this file."""

PHASE2B_BOX = """## PHASE 2b — The mind checks its own notes
- **WHAT LOADS:** `memory_v1.json` (V1's notes) and `learning_logs.json` (the life record).
- **WHAT HAPPENS:** the mind reads each of its own notes and marks it **PROVED** (its record holds a line that proves it — copied word for word, checked like Gate 1) or **GUESSED** (it never truly saw it happen). Our code never edits a note's rule — it only attaches the mind's own mark.
- **SAVED:** `memory_v1.json` again, now with the marks inside — so the marks cross with the memory in Phase 4."""

PHASE2B_CODE = """# ================= PHASE 2b - THE MIND CHECKS ITS OWN NOTES =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
try:
    mem_v1 = imp.phase_audit(mind, logs, mem_v1)
    a = mem_v1.get("audit", {})
    print(f"Phase 2b done: {a.get('proved', 0)} notes PROVED, {a.get('guessed', 0)} GUESSED, {a.get('unmarked', 0)} unmarked.")
except ab.BudgetExhausted as e:
    print(f"\\nSTOPPED CLEANLY: {e}")
    print("Everything done so far is saved. Re-run THIS phase cell tomorrow - it resumes.")"""

PHASE5B_BOX = """## PHASE 5b — The practice league: V2 earns its exam
- **WHAT LOADS:** `shell_v2.py` (the body from Phase 5), `memory_v2.json` (the crossed memory), and `memory_v1.json` + `learning_logs.json` (for V1's bar).
- **WHAT HAPPENS:** first **V1 plays the practice levels** (L4, L6, P1, P2 — new levels, never the exam levels) — its total is **the bar**. Then V2 plays them and gets its **marks**: score, steps, circles (cells visited twice), crash line. Then **the mind itself decides**: REDESIGN (first a plan in words, then a new body) or EXAM (it is ready). A new body **stays only if its practice total beats the best so far** — the line cannot go backwards. At most **5 generations** and **10 design tries**, fixed before the run.
- **SAVED:** `practice.json` (the bar, every generation's marks, the decision) and `shell_gen1.py`, `shell_gen2.py`, ... At the end, the best body becomes `shell_v2.py` — that is the body the exam in Phase 6 will use."""

PHASE5B_CODE = """# ================= PHASE 5b - PRACTICE LEAGUE (V2 earns its exam) =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    practice = imp.phase_practice(mind, logs, mem_v1, mem_v2)
    print(f"Phase 5b done: best generation {practice['best_gen']} scored {practice['best_total']} vs V1's bar {practice['bar']['total']} - {'PASSED' if practice['passed_bar'] else 'did not pass'}. The exam will use that body.")
except ab.BudgetExhausted as e:
    print(f"\\nSTOPPED CLEANLY: {e}")
    print("Everything done so far is saved. Re-run THIS phase cell tomorrow - it resumes.")"""

PHASE6G_BOX = """## PHASE 6g — Check plays: the exam, 2 more times
- **WHAT LOADS:** `shell_v2.py` (the exam body), the human shell, `memory_v2.json`.
- **WHAT HAPPENS:** arms **B, C and D** play the same exam levels **2 more times**. One game can be lucky or unlucky — in the last life, one game flipped B and C. These extra plays are reported next to the real exam, so nobody has to trust a single game.
- **SAVED:** `arms_check.json`. The official score is still Phase 6 — these are check plays only."""

PHASE6G_CODE = """# ================= PHASE 6g - CHECK PLAYS (the exam, 2 more times) =================
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    check_plays = imp.phase_check_plays(mind, mem_v2)
    for i, rnd in enumerate(check_plays["rounds"], 1):
        print(f"Check round {i}: B {sum(r['won'] for r in rnd['B'])}/3 - C {sum(r['won'] for r in rnd['C'])}/3 - D {sum(r['won'] for r in rnd['D'])}/3")
    print("Phase 6g done: every check play saved in arms_check.json.")
except ab.BudgetExhausted as e:
    print(f"\\nSTOPPED CLEANLY: {e}")
    print("Everything done so far is saved. Re-run THIS phase cell tomorrow - it resumes.")"""

out = []
for c in cells:
    s = src_of(c)
    t = c["cell_type"]

    # 1. title
    if t == "markdown" and s.startswith("# AGI Brick"):
        out.append(md(TITLE))
        continue

    # 2. the files table: 8 -> 9 files, add the improve.py row
    if t == "markdown" and "The 8 code files written in Step 3" in s:
        s2 = s.replace("The 8 code files written in Step 3",
                       "The 9 code files written in Step 3")
        anchor = "| `agi_brick_groq.py` | **The director** — the phase functions: learning, notes, migration, shell design, arms, score. |"
        assert anchor in s2
        s2 = s2.replace(anchor, anchor + "\n| `improve.py` | **The improvement round** — the note audit, the practice league, the generations, the check plays. It sits on top of the director and changes none of it. |")
        out.append(md(s2))
        continue

    # 5. Phase 1 explanation box
    if t == "markdown" and s.startswith("## PHASE 1 — Learning: V1 lives the world\n- **WHAT LOADS:**"):
        out.append(md(PHASE1_BOX))
        continue

    # export box: 8 -> 9 code files
    if t == "markdown" and "plus the 8 code files" in s:
        out.append(md(s.replace("plus the 8 code files", "plus the 9 code files")))
        continue

    if t == "code":
        # 4. setup: load improve.py too
        if s.startswith("# ================= SETUP"):
            s2 = s.replace('print("Setup done. Now run the phases in order: 1, 2, 3, 4, 5, 6, 7.")',
                           'import improve as imp\n'
                           'print("Improvement file loaded: learning set", imp.LEARN_LEVELS, "| practice set", imp.PRACTICE_LEVELS)\n'
                           'print("Setup done. Now run the phases in order: 1, 2, 2b, 3, 4, 5, 5b, 6, 6g, 7.")')
            assert "import improve as imp" in s2
            c = _copy.deepcopy(c)
            c["source"] = s2
            out.append(c)
            continue

        # 5. Phase 1 code: the bigger learning set
        if "logs = ab.phase_learn(mind)" in s:
            c = _copy.deepcopy(c)
            c["source"] = s.replace("logs = ab.phase_learn(mind)",
                                    "logs = imp.phase_learn_plus(mind)")
            out.append(c)
            continue

        # 9. Phase 7 code: add the improvement record
        if s.startswith("# ================= PHASE 7"):
            s2 = s.replace('print("Phase 7 done: run_summary.json written.")',
                           'imp.patch_summary(logs, mem_v1)\n'
                           'print("Phase 7 done: run_summary.json written (with the improvement record).")')
            assert "patch_summary" in s2
            c = _copy.deepcopy(c)
            c["source"] = s2
            out.append(c)
            continue

        # 10. score cell: show the improvement record too
        if 'print("B beats C:", "YES" if s["B_beats_C"] else "NO")' in s:
            s2 = s.replace('    print("B beats C:", "YES" if s["B_beats_C"] else "NO")',
                           '    print("B beats C:", "YES" if s["B_beats_C"] else "NO")\n'
                           '    imp_rec = s.get("improvement") or {}\n'
                           '    if imp_rec:\n'
                           '        a = imp_rec.get("audit") or {}\n'
                           '        print(f"Note audit: {a.get(\'proved\', 0)} PROVED - {a.get(\'guessed\', 0)} GUESSED - {a.get(\'unmarked\', 0)} unmarked")\n'
                           '        print(f"Practice: V1 bar {imp_rec.get(\'practice_bar_v1_total\')} - best self-made body {imp_rec.get(\'practice_best_total\')} (generation {imp_rec.get(\'practice_best_generation\')}) - passed the bar: {\'YES\' if imp_rec.get(\'practice_passed_bar\') else \'NO\'}")\n'
                           '        print("Check plays (B/C/D wins per round):", imp_rec.get("check_plays"))')
            assert "imp_rec" in s2
            c = _copy.deepcopy(c)
            c["source"] = s2
            out.append(c)
            continue

        # 11. export: include improve.py
        if s.startswith("# ================= EXPORT"):
            s2 = s.replace('"agi_brick_groq.py", "run_api_life.py"',
                           '"agi_brick_groq.py", "improve.py", "run_api_life.py"')
            assert '"improve.py"' in s2
            c = _copy.deepcopy(c)
            c["source"] = s2
            out.append(c)
            continue

    out.append(c)

    # 3. after the last writefile (test_pool_run.py): the improve.py writefile
    if t == "code" and s.startswith("%%writefile test_pool_run.py"):
        out.append(code("%%writefile improve.py\n" + IMPROVE_SRC))

    # 6. after Phase 2 code: the audit (Phase 2b)
    if t == "code" and s.startswith("# ================= PHASE 2 - NOTES"):
        out.append(md(PHASE2B_BOX))
        out.append(code(PHASE2B_CODE))

    # 7. after the Phase 5 peek: the practice league (Phase 5b)
    if t == "code" and s.startswith("# ================= SEE THE LOADING"):
        out.append(md(PHASE5B_BOX))
        out.append(code(PHASE5B_CODE))

    # 8. after Phase 6f (Arm D): the check plays (Phase 6g)
    if t == "code" and s.startswith("# ================= PHASE 6 - ARM D"):
        out.append(md(PHASE6G_BOX))
        out.append(code(PHASE6G_CODE))

nb["cells"] = out
DST.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print(f"built {DST.name}: {len(out)} cells (explained had {len(cells)})")
