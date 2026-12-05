"""Build AGI_Brick_Life_IMPROVED_ROUND2_on_Kaggle.ipynb from the IMPROVED
notebook: same visual board, same divided sections, same cells - except the
round-2 changes (title, writefile improve2.py, Setup import, the standard
RESUME - round 2 is a NEW life, nothing from round 1 is restored -,
Phase 5 -> phase_shell2, Phase 5b -> phase_practice2, Phase 7 ->
patch_summary2, a crash-proof score cell, EXPORT gains improve2.py).
The keys cell keeps its placeholders in this study copy."""
import json
from pathlib import Path

HERE = Path(__file__).parent
nb = json.loads((HERE / "AGI_Brick_Life_IMPROVED_on_Kaggle.ipynb").read_text())
imp2_src = (HERE / "groq_life" / "improve2.py").read_text()


def src_of(c):
    s = c["source"]
    return s if isinstance(s, str) else "".join(s)


def set_src(c, text):
    c["source"] = text


cells = nb["cells"]

# ---- 1. title markdown (cell 0)
set_src(cells[0], """# AGI Brick — the IMPROVEMENT life, ROUND 2 — in PHASES — EXPLAINED edition

**A NEW life, lived under the round-2 rules.** New learning, new notes, new crossed memory, new probe, new exam — the whole life runs from the start, with the four round-2 fixes inside it:

1. **The mind sees its own probe play** — after a lost entry test, the next try gets the full step record of its own probe game.
2. **Edit your best self** — redesigns start from the mind's own best shell code in this life, not from zero.
3. **A practice ladder** — Q1 key-door, Q2 fire, Q3 portal, Q4 gem: easy → hard, one new rule per rung. V1's total on the ladder is the bar.
4. **Money split, fixed in advance** — the shell phase may spend at most 500,000 tokens, the practice ladder at most 600,000. The exam's share can never be eaten again.

The visual board and the divided sections are exactly as in the previous books. Nothing here promises a win — it promises a fair road and an exam that always runs.""")

# ---- 2. Setup cell: import improve2 too
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "code" and s.startswith("# ================= SETUP"):
        s = s.replace(
            'print("Improvement file loaded: learning set", imp.LEARN_LEVELS, "| practice set", imp.PRACTICE_LEVELS)',
            'print("Improvement file loaded: learning set", imp.LEARN_LEVELS, "| practice set", imp.PRACTICE_LEVELS)\n'
            'import improve2 as imp2\n'
            'print("Round 2 file loaded: ladder", imp2.LADDER_LEVELS, "| probe tries", imp2.MAX_PROBE_TRIES, '
            '"| shell token cap", imp2.SHELL_TOKEN_CAP, "| practice token cap", imp2.PRACTICE_TOKEN_CAP)')
        set_src(c, s)
        break
else:
    raise SystemExit("setup cell not found")

# ---- 3. RESUME cell: the standard one (this book's OWN life only - round 2
# is a NEW life, so nothing from round 1 is ever restored)
_orig = json.loads((HERE / "AGI_Brick_Life_IMPROVED_on_Kaggle.ipynb").read_text())
_std_resume = next(src_of(c) for c in _orig["cells"]
                   if src_of(c).startswith("# ================= RESUME"))
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "code" and s.startswith("# ================= RESUME"):
        set_src(c, _std_resume)
        break
else:
    raise SystemExit("resume cell not found")

# ---- 4. Phase 5 markdown + code -> round 2
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "markdown" and "PHASE 5 — V2 is written" in s:
        set_src(c, s + "\n\n**ROUND 2:** up to 12 tries. A lost probe hands the mind its own probe game to study. Every try after the first scored shell edits the best shell so far in this life.")
    if c["cell_type"] == "code" and s.startswith("# ================= PHASE 5 - V2 SHELL DESIGN + PROBE"):
        set_src(c, """# ================= PHASE 5 (ROUND 2) - V2 SHELL, WITH ITS OWN PROBE RECORD =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    _, checks2 = imp2.phase_shell2(mind, logs, mem_v2)
    _p2 = checks2.get("probe2", {})
    print(f"Phase 5 (round 2) done: probe {'PASSED' if _p2.get('passed') else 'not passed'} - {_p2.get('decision', '')} - shell_v2.py holds the best shell.")
except ab.BudgetExhausted as e:
    print(f"\\nSTOPPED CLEANLY: {e}")
    print("Everything done so far is saved. Re-run THIS phase cell tomorrow - it resumes.")
""")

# ---- 5. Phase 5b markdown + code -> the ladder
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "markdown" and "PHASE 5b — The practice league" in s:
        set_src(c, s + "\n\n**ROUND 2 — THE LADDER:** Q1 key-door, Q2 fire, Q3 portal, Q4 gem — easy → hard, one new rule per rung. Redesigns edit the best ladder body. The ladder may spend at most 600,000 tokens; then the exam runs on what is left. When it ends, the best body re-takes the entry probe, once, on the record.")
    if c["cell_type"] == "code" and s.startswith("# ================= PHASE 5b - PRACTICE LEAGUE"):
        set_src(c, """# ================= PHASE 5b (ROUND 2) - THE PRACTICE LADDER =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    practice2 = imp2.phase_practice2(mind, logs, mem_v1, mem_v2)
    print(f"Phase 5b (round 2) done: best ladder generation {practice2['best_gen']} scored {practice2['best_total']} vs V1's bar {practice2['bar']['total']} - {'PASSED' if practice2['passed_bar'] else 'did not pass'}. The exam will use that body.")
except ab.BudgetExhausted as e:
    print(f"\\nSTOPPED CLEANLY: {e}")
    print("Everything done so far is saved. Re-run THIS phase cell tomorrow - it resumes.")
""")

# ---- 6. Phase 7 code: add the round-2 record
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "code" and s.startswith("# ================= PHASE 7 - FINAL SCORE"):
        s = s.replace("imp.patch_summary(logs, mem_v1)",
                      "imp2.patch_summary2(logs, mem_v1)")
        s = s.replace('print("Phase 7 done: run_summary.json written (with the improvement record).")',
                      'print("Phase 7 done: run_summary.json written (with the improvement records, rounds 1 and 2).")')
        set_src(c, s)
        break
else:
    raise SystemExit("phase 7 cell not found")

# ---- 7. score cell: crash-proof + round-2 lines
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "code" and s.startswith("import json, os"):
        set_src(c, """import json, os
p = "agi_brick_pool_data/run_summary.json"
if os.path.exists(p):
    s = json.load(open(p))
    print("THIS RUN · mind: gpt-oss-120b · weights frozen")
    print("Memory crossed:", "YES" if s["memory_crossed"] else "NO", "· migration:", s["migration"])
    for arm in ["A", "B", "C", "D"]:
        a = (s.get("arms") or {}).get(arm)
        if a:
            print(f'Arm {arm}: {a["wins"]}/3 · scores {a["scores"]}')
        else:
            print(f"Arm {arm}: never played")
    if "B_beats_C" in s:
        print("B beats C:", "YES" if s["B_beats_C"] else "NO")
    imp_rec = s.get("improvement") or {}
    if imp_rec:
        a = imp_rec.get("audit") or {}
        print(f"Note audit: {a.get('proved', 0)} PROVED - {a.get('guessed', 0)} GUESSED - {a.get('unmarked', 0)} unmarked")
        print(f"Practice (round 1): V1 bar {imp_rec.get('practice_bar_v1_total')} - best self-made body {imp_rec.get('practice_best_total')} (generation {imp_rec.get('practice_best_generation')}) - passed the bar: {'YES' if imp_rec.get('practice_passed_bar') else 'NO'}")
    r2 = s.get("improvement_round2") or {}
    if r2:
        print(f"Probe (round 2): passed {'YES' if r2.get('probe2_passed') else 'NO'} - tries {r2.get('probe2_tries')} - best {r2.get('probe2_best_score')} ({r2.get('probe2_best_source')})")
        print(f"Final probe re-take: {r2.get('probe2_final')}")
        print(f"Ladder (round 2): V1 bar {r2.get('ladder_bar_v1_total')} - best self-made body {r2.get('ladder_best_total')} (generation {r2.get('ladder_best_generation')}) - passed the bar: {'YES' if r2.get('ladder_passed_bar') else 'NO'}")
        print("Check plays (B/C/D wins per round):", r2.get("check_plays"))
else:
    print("No summary yet — the life has not finished (budget stop or still running). Run the life cell again to resume.")
""")
        break
else:
    raise SystemExit("score cell not found")

# ---- 8. EXPORT: include improve2.py
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "code" and s.startswith("# ================= EXPORT"):
        s = s.replace('"agi_brick_groq.py", "improve.py",', '"agi_brick_groq.py", "improve.py", "improve2.py",')
        set_src(c, s)
        break
else:
    raise SystemExit("export cell not found")

# ---- 8b. the Step-3 explainer now counts 10 code files
for c in cells:
    s = src_of(c)
    if c["cell_type"] == "markdown" and "The 9 code files written in Step 3" in s:
        set_src(c, s.replace("The 9 code files", "The 10 code files"))

# ---- 9. insert the improve2.py writefile right after the improve.py writefile
idx = next(i for i, c in enumerate(cells)
           if src_of(c).startswith("%%writefile improve.py"))
new_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": "%%writefile improve2.py\n" + imp2_src,
}
cells.insert(idx + 1, new_cell)

out = HERE / "AGI_Brick_Life_IMPROVED_ROUND2_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written:", out.name, "| cells:", len(nb["cells"]))
# verify the embedded improve2.py is byte-identical to the file on disk
chk = json.loads(out.read_text())
for c in chk["cells"]:
    s = src_of(c)
    if s.startswith("%%writefile improve2.py"):
        assert s.split("\n", 1)[1] == imp2_src, "improve2 embed mismatch"
        print("improve2.py embed: byte-identical OK")
        break
