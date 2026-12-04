"""Build AGI_Brick_Life_GEMINI_on_Kaggle.ipynb.

The Flash-Lite life: the exact same phase code as every other life
(agi_brick_groq.py phase functions, unchanged), divided into PHASE cells
like the PHASES book, but the mind is gemini-3.5-flash-lite on the AI
Studio free tier, spoken to through the official google-genai SDK
(GeminiPool). The local deliverable carries PLACEHOLDER keys only; the
filled copy lives solely in Umer's private Kaggle kernel.

Budget shape: 500 calls/day PER PROJECT (Pacific day, resets 1:00 PM
PKT), pool self-cap 480/door/day. When the day's calls are spent the
pool raises BudgetExhausted and the phase cell stops cleanly; re-running
the notebook after the reset resumes from the saved phase files.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "groq_life"
live = json.loads((HERE / "AGI_Brick_Life_LIVE_on_Kaggle.ipynb").read_text())
lc = live["cells"]  # 5 step-3 md, 14 board md, 15 board code are reused


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text}


def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text}


def writefile(name):
    body = (SRC / name).read_text()
    return code(f"%%writefile {name}\n" + body)


STOP = '''except ab.BudgetExhausted as e:
    print(f"\\nSTOPPED CLEANLY: {e}")
    print("Everything done so far is saved. After the next 1:00 PM PKT reset, re-run the Setup cell, then THIS phase cell - it resumes.")'''

cells = []
cells.append(md("""# AGI Brick — a life on a NEW mind: Gemini 3.5 Flash-Lite

The **same test** as every life before it — same world, same phases, same gates, same shell spec — but the mind behind the doors is different: **Google's Gemini 3.5 Flash-Lite**, on the free AI Studio tier, spoken to through Google's official SDK. (The Groq lives ran the 120B open model; this one asks whether a *different* mind's own V2 can carry its memory across and win.)

The life is **divided into phases**. Run the cells **in order**, one phase at a time:

- **Phase 1** — Learning: V1 lives the world (dies on the fire, learns the shield)
- **Phase 2** — Notes: V1 writes its memory (Gate 1 checks every quote)
- **Phase 3** — Arm A: V1 takes the exam with its own memory
- **Phase 4** — Migration: the model designs V2's memory format and moves its memory across
- **Phase 5** — V2 shell: the model writes its own new body and must pass the L1 probe
- **Phase 6** — Ablation + Arms B (V2 + crossed memory), C (V2 + EMPTY memory), D (human shell + crossed memory)
- **Phase 7** — The final score

**Budget:** the free tier allows **500 calls per day per project**, resetting at midnight Pacific = **1:00 PM PKT**. The pool caps itself at 480 per key per day. When the day's calls are spent, a phase **stops cleanly** — everything done is saved. After the reset, run Steps 1–5 again in the new session, then re-run the phase cell you reached; finished work is skipped automatically. Kaggle **Internet must be ON** (right panel → Settings → Internet)."""))

cells.append(md("""## Step 1 — Your Gemini keys (AI Studio)

Paste your AI Studio API keys between the quotes. Each key is a **door**; keys from *different projects* each bring their own 500 calls a day. The values are written to `gemini_keys.json` in this session only and are **never printed**."""))
cells.append(code('''# ================= KEYS - written to gemini_keys.json, never printed =================
import json
from pathlib import Path

GEMINI_KEYS = [
    "PUT-GEMINI-KEY-1-HERE",
    "PUT-GEMINI-KEY-2-HERE",
]
Path("gemini_keys.json").write_text(json.dumps({"gemini_keys": GEMINI_KEYS}))
print(f"{len(GEMINI_KEYS)} key slot(s) written to gemini_keys.json (values never printed).")'''))

cells.append(md("""## Step 2 — Install the Google SDK (run once)

The pool speaks to Gemini through Google's official `google-genai` SDK. (Checked 2026-11-26: raw HTTPS calls with the key in a header are refused by Google for these keys — the SDK is the road that answers.)"""))
cells.append(code("!pip install -q google-genai python-dotenv"))

cells.append(lc[5])  # step 3 md
for _name in ("gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
              "gemini_pool.py", "agi_brick_groq.py", "test_stub_run.py",
              "run_gemini_life.py"):
    cells.append(writefile(_name))

cells.append(lc[14])  # board md
cells.append(lc[15])  # board code, unchanged

cells.append(md("""## Step 5 — Setup: the mind (run this once in every new session)

This builds the Gemini key pool, points every phase at the `gemini_life_data` folder, and puts the board player in charge. If you open a **new Kaggle session** later, run Steps 1–5 again (fast and safe), then carry on with the phase you reached."""))
cells.append(code('''# ================= SETUP - the Gemini mind behind the doors =================
import sys
from pathlib import Path
sys.path.insert(0, ".")
import agi_brick_groq as ab
from gemini_pool import GeminiPool

OUT = Path("gemini_life_data")
OUT.mkdir(parents=True, exist_ok=True)
pool = GeminiPool(OUT)
print("Doors loaded (labels only):", ", ".join(d[0] for d in pool.doors))
for row in pool.pool_status():
    print(" ", row)
ab.GroqMind = lambda o: pool           # the pool IS the mind
ab.OUT = OUT                           # all phases save/load state in this folder
ab.run_episode = run_episode_visual    # every game in every phase plays on the board
mind = pool
print("Setup done. Now run the phases in order: 1, 2, 3, 4, 5, 6, 7.")'''))

cells.append(md("""## RESUME — only if you are continuing from a saved lineage.zip

Skip this on a fresh start. But if an earlier session **stopped** and you downloaded its `lineage.zip` (the EXPORT cell at the end makes it): **upload that zip into this session** (drag it into the file area on the right), run the Setup cell above, then run this cell — it puts the saved `gemini_life_data` folder back, and you continue with the phase cell where the run stopped. Finished phases are skipped automatically."""))
cells.append(code('''# ================= RESUME - restore saved progress from lineage.zip =================
import zipfile
from pathlib import Path

if Path("lineage.zip").exists():
    with zipfile.ZipFile("lineage.zip") as _z:
        _z.extractall(".")
    _done = sorted(p.name for p in Path("gemini_life_data").glob("*") if p.is_file())
    print(f"Progress restored from lineage.zip - {len(_done)} saved files in gemini_life_data.")
    print("Now run the phase cell where the run stopped. Finished phases are skipped.")
else:
    print("No lineage.zip in this session - fresh start. Just run Phase 1.")'''))

cells.append(md("""## PHASE 1 — Learning: V1 lives the world

V1 plays L1, L2 and L3 with no memory at all. **Watch L2:** on the first try it steps on the fire and **dies** — then it learns to pick up the shield orb first and wins. That death, and that lesson, is the brick this whole experiment is built on."""))
cells.append(code(f'''# ================= PHASE 1 - LEARNING (V1 lives, dies, learns) =================
try:
    logs = ab.phase_learn(mind)
    print(f"Phase 1 done: {{len(logs)}} learning episodes saved.")
{STOP}'''))

cells.append(md("""## PHASE 2 — Notes: V1 writes its memory (Gate 1)

V1 turns its life into written notes — the rules it learned, each with one line of the world's feedback copied **word for word** as proof. Gate 1 drops any note whose quote is not an exact copy."""))
cells.append(code(f'''# ================= PHASE 2 - NOTES (Gate 1) =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
try:
    mem_v1 = ab.phase_notes(mind, logs)
    print(f"Phase 2 done: {{len(mem_v1['notes'])}} notes, {{len(mem_v1['store']['facts'])}} store facts.")
{STOP}'''))

cells.append(md("""## PHASE 3 — Arm A: V1 takes the exam with its own memory

The same V1 body, now carrying the notes it wrote, plays the 3 exam levels. This is the score V2 will be compared against."""))
cells.append(code(f'''# ================= PHASE 3 - ARM A (V1 + own memory) =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
try:
    arm_a = ab.phase_arm_a(mind, logs, mem_v1)
    print(f"Phase 3 done: Arm A wins {{sum(r['won'] for r in arm_a)}}/3.")
{STOP}'''))

cells.append(md("""## PHASE 4 — Migration: the memory crosses into V2's own format

The model **designs the memory format its next self will carry** and moves every note and fact into it. Our code only checks: every note is there, every evidence quote is carried **word for word**, every fact is present. Nothing is hand-fixed — if a lesson is wrong, it crosses wrong, and that is data."""))
cells.append(code(f'''# ================= PHASE 4 - MIGRATION (memory crosses) =================
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
try:
    mem_v2, mig_note = ab.phase_migrate(mind, mem_v1)
    checks = ab.load("checks.json", {{}})
    checks["migration"] = mig_note
    ab.save("checks.json", checks)
    print(f"Phase 4 done: migration {{mig_note}} - {{len(mem_v2.get('entries', []))}} entries crossed.")
{STOP}'''))

cells.append(md("""## PHASE 5 — V2 is written: the model designs its own new body

First the model writes **advice to its future self**. Then, from the spec alone (it never sees V1's code), it writes a new agent shell — its V2 body. Each try must pass a smoke test, then the **probe**: the shell must WIN L1 with the real mind and the crossed memory. Up to 6 tries."""))
cells.append(code(f'''# ================= PHASE 5 - V2 SHELL DESIGN + PROBE =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    _, checks = ab.phase_shell(mind, logs, mem_v2)
    print(f"Phase 5 done: probe {{'PASSED' if checks.get('probe', {{}}).get('passed') else 'kept best shell'}} - shell_v2.py is written.")
{STOP}'''))

cells.append(md("""## PHASE 6 — Ablation + the exam arms: B, C, D

First the **ablation**: V2's shell is fed a nonsense mind ("banana banana"). It must NOT win — if it did, the shell would not be using the mind at all and the whole run would be invalid.

Then the three arms, same levels, same mind:
- **Arm B** — V2's own shell + the **crossed memory** (the brick test: on L2, first try, it must take the shield and NOT burn)
- **Arm C** — V2's own shell + **EMPTY memory** (the control: if B does not beat C, the memory did nothing)
- **Arm D** — a **human-written** shell + the crossed memory (does the model's own body beat ours?)"""))
cells.append(code(f'''# ================= PHASE 6 - ABLATION + ARMS B / C / D =================
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
if "checks" not in globals():
    checks = ab.load("checks.json", {{}})
try:
    arms = ab.phase_arms(mind, mem_v2, checks)
    for _k in ("B", "C", "D"):
        if _k in arms:
            print(f"Arm {{_k}} wins {{sum(r['won'] for r in arms[_k])}}/3")
    print("Phase 6 done.")
{STOP}'''))

cells.append(md("""## PHASE 7 — The final score

Writes `run_summary.json` and prints the simple score: did the memory cross, and how many of the 3 levels did each arm win."""))
cells.append(code(f'''# ================= PHASE 7 - FINAL SCORE =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
if "arm_a" not in globals():
    arm_a = ab.load("arm_a.json")
if "arms" not in globals():
    arms = ab.load("arms.json", {{}})
_checks_now = ab.load("checks.json", {{}})
summary = ab.phase_summary(logs, mem_v1, mem_v2, _checks_now.get("migration", ""),
                           arm_a, arms, _checks_now)
print("Phase 7 done: run_summary.json written.")'''))

cells.append(md("""## The score — read it any time after Phase 7

The simple score, the way this experiment is always reported: **(1)** did the memory cross, **(2)** how many of the 3 levels Arm B won, **(3)** how many Arm D won — plus the two checks that make B's number mean something: B must beat C, and the ablation must be valid."""))
cells.append(code('''# ================= SCORE - the simple summary =================
import json
from pathlib import Path

_s = json.loads(Path("gemini_life_data/run_summary.json").read_text())
print("Memory crossed:", "YES" if _s.get("memory_crossed") else "NO")
for _k in ("A", "B", "C", "D"):
    _arm = (_s.get("arms") or {}).get(_k)
    if _arm is not None:
        print(f"Arm {_k} wins: {_arm.get('wins')}/3")
print("B beats C:", "YES" if _s.get("b_beats_c") else "NO")
print("Ablation valid:", "YES" if (_s.get("ablation") or {}).get("valid") else "NO")'''))

cells.append(md("""## EXPORT — lineage.zip: everything in one file (run this last)

Packs **everything** into one `lineage.zip` in the working folder: the whole `gemini_life_data` folder (learning logs, both memories, V2's shell and every try, the self-advice, arm scores, checks, the full call log, the run summary) **plus** the life's code files — so the whole life can be filed, shared, or checked later from this one zip.

**Your keys are NEVER zipped** — `gemini_keys.json` is left out on purpose. Download `lineage.zip` from the session's Output and keep it (or send it to be checked)."""))
cells.append(code('''# ================= EXPORT - lineage.zip (everything, no keys) =================
import zipfile
from pathlib import Path

_code_files = ["gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
               "gemini_pool.py", "agi_brick_groq.py", "run_gemini_life.py", "test_stub_run.py"]
_zip_path = Path("lineage.zip")
_n = 0
with zipfile.ZipFile(_zip_path, "w", zipfile.ZIP_DEFLATED) as _z:
    for _p in sorted(Path("gemini_life_data").rglob("*")):
        if _p.is_file():
            _z.write(_p, _p.as_posix()); _n += 1
    for _name in _code_files:
        if Path(_name).exists():
            _z.write(_name); _n += 1
_names = zipfile.ZipFile(_zip_path).namelist()
assert "gemini_keys.json" not in _names and "keys.json" not in _names, "keys must never be zipped"
print(f"lineage.zip written: {_n} files, {_zip_path.stat().st_size:,} bytes")
print("inside:", ", ".join(sorted(_names)))'''))

nb = {"cells": cells, "metadata": live["metadata"], "nbformat": 4, "nbformat_minor": 5}
out = HERE / "AGI_Brick_Life_GEMINI_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written", out, len(cells), "cells,", out.stat().st_size, "bytes")
