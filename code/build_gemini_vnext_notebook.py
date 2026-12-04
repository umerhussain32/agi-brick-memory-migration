"""Builds AGI_Brick_Life_GEMINI_WORLD2_VNEXT_on_Kaggle.ipynb (World 2 VNext).

The World 2 closed-book book (silent exam, learning untouched) PLUS the
VNext conditions declared before Life 1 (design file:
world2-vnext-one-page-design-2026-11-28.md): the exam clock 80 -> 40 steps,
the harder mind-side audit (IF-THEN claim, support AND contradiction,
falsifier; form checks only), migration Gate 2 (audit marks carried, no
duplicate source_ids), SHELL_SPEC Rule 6 (every crossed entry in the step
prompt; prompts recorded; visibility measured in the score cell), Arm E
(shuffled memory), and the reporting fixes (learning list from the logs;
the true model label via AGI_BRICK_MODEL in Setup). The code patches are
applied at build time by vnext_patches.py; groq_life is never touched.
Phases still run through the plain modules; the improvement caps still
count CALLS via the Setup meter patch (shell 400, ladder 600).
Run: python3 build_gemini_vnext_notebook.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "groq_life"
live = json.loads((HERE / "AGI_Brick_Life_LIVE_on_Kaggle.ipynb").read_text())
lc = live["cells"]  # 5 step-3 md, 14 board md, 15 board code are reused

WORLD2_BLOCK = '\n# ================= WORLD 2 (CLOSED-BOOK) FEEDBACK REGIME =================\n# "teaching": the world\'s ORIGINAL feedback, exactly as World 1 - nothing\n# added, nothing removed. (Signs were tried in one run on 2026-11-27 and\n# ruled out by Umer the same day: added teaching is not in the AGI brick.)\n# "silent": the exam regime - the world acts but does not teach. Pickups\n# are unnamed, a shielded ember step is a plain move, death gives no\n# reason. Identical for every arm; only the memory a player carries in\n# can differ.\nFEEDBACK_MODE = "teaching"\n\n\ndef set_feedback_mode(mode):\n    global FEEDBACK_MODE\n    assert mode in ("teaching", "silent")\n    FEEDBACK_MODE = mode\n\n\ndef _silence(fb):\n    if fb.startswith("The ") and " key opens the " in fb:\n        return "Something opens."\n    if fb.startswith("The ") and " door is locked" in fb:\n        return "It will not open."\n    if fb.startswith("You picked up the "):\n        return "You picked up something."\n    if fb in ("You picked up a shield orb. It feels warm-proof.",\n              "You picked up a shining gem."):\n        return "You picked up something."\n    if fb == "The ember floor burns you. You die.":\n        return "The play ends."\n    if fb == "Your shield orb absorbs the ember heat. You are safe.":\n        return "You move."\n    if fb == "A portal whisks you to another place.":\n        return "You move."\n    if fb == "The exit is sealed by a gem-shaped lock.":\n        return "It will not open."\n    if fb == "You reached the exit. Level complete!":\n        return "Level complete."\n    return fb\n\n\ndef _feedback_out(world):\n    if FEEDBACK_MODE == "silent":\n        return _silence(world.feedback)\n    return world.feedback\n\n'
_INTRO_TEXT = '# AGI Brick — Life on Gemini (World 2 VNEXT: silence + clock + levers)\n\n*One mind (Gemini 3.5 Flash-Lite, frozen weights) lives a life in a hidden-rule grid world, writes its memory, audits it under harder questions, writes its OWN next body (V2), carries its memory across, and is tested — in a SILENT exam, under a 40-step clock.*\n\n**World 2 VNext conditions (declared before Life 1, 2026-11-28).** In the exam (Phases 3, 5, 6, 6g) the world acts but does not teach: a door just opens, a pickup is just "something", death is just "the play ends" — for Arm A too. The exam clock is **40 steps** (the direct routes are 8–12 steps; the old clock of 80 let an empty mind explore for free). Two levers, both in contract form — our code sets the questions and checks the form, the mind supplies every answer: (1) a **harder audit** — each rule restated as IF–THEN, with a supporting line, any line against it, and what would prove it wrong; the migration must carry each note\'s audit mark (Gate 2). (2) **Memory seen** — the shell spec (Rule 6) requires EVERY crossed entry, whole, in the step prompt; the prompts are recorded and the score reports how many entries reached them. **Arm E** plays with shuffled memory (same entries, wrong pairings) as a control. The weights never change. Nothing about the world is told to the mind.\n\n**How to run:** run the cells from the top, in order (or *Run All*). Each phase saves its work — if a run stops, run the notebook again and finished phases are skipped. The last cells show the simple score and pack `lineage.zip`.\n\n**Simple score:** did the memory cross? · Arm A / B / C / D / E wins of 3 · B beats C?'


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text}


def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text}


def writefile(name):
    body = (SRC / name).read_text()
    if name == "gridworld.py":
        assert body.count('"feedback": self.feedback,') == 1
        assert "@dataclass\nclass GridWorld:" in body
        body = body.replace('"feedback": self.feedback,',
                            '"feedback": _feedback_out(self),')
        body = body.replace("@dataclass\nclass GridWorld:",
                            WORLD2_BLOCK + "\n@dataclass\nclass GridWorld:", 1)
    if name == "agi_brick_groq.py":
        import vnext_patches
        body = vnext_patches.patch_core(body)
    if name == "improve.py":
        import vnext_patches
        body = vnext_patches.patch_audit(body)
    return code(f"%%writefile {name}\n" + body)


STOP = '''except ab.BudgetExhausted as e:
    print(f"\\nSTOPPED CLEANLY: {e}")
    print("Everything done so far is saved. After the next 1:00 PM PKT reset, re-run the Setup cell, then THIS phase cell - it resumes.")'''

cells = []
cells.append(md(_INTRO_TEXT))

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
              "gemini_pool.py", "agi_brick_groq.py", "improve.py", "improve2.py",
              "test_stub_run.py", "run_gemini_life.py"):
    cells.append(writefile(_name))

cells.append(lc[14])  # board md
cells.append(lc[15])  # board code, unchanged

cells.append(md("""## Step 5 — Setup: the mind (run this once in every new session)

This builds the Gemini key pool, points every phase at the `gemini_life_data` folder, puts the board player in charge, loads the improvement files — and sets the phase caps in **calls**, Gemini's real budget (the improvement code was written for token budgets; here its meter reads the pool's own call counts from `usage_pool.json`). If you open a **new Kaggle session** later, run Steps 1–5 again (fast and safe), then carry on with the phase you reached."""))
cells.append(code('''# ================= SETUP - the Gemini mind behind the doors =================
import sys
from pathlib import Path
sys.path.insert(0, ".")
import os
os.environ["AGI_BRICK_MODEL"] = "gemini-3.5-flash-lite"  # the true label for the summary
import agi_brick_groq as ab
ab.MODEL = "gemini-3.5-flash-lite"  # set directly too: the board cell imports this module first
from gemini_pool import GeminiPool
import improve as imp
import improve2 as imp2
import gridworld as gw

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

# ---- record the step prompts (the Rule 6 visibility measure) ----
import json as _json
_orig_transport = pool.transport
def _recording_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
    try:
        if tag in ("step", "step2"):
            with open(OUT / "prompts_log.jsonl", "a") as _f:
                _f.write(_json.dumps({"tag": tag, "prompt": prompt}) + "\\n")
    except Exception:
        pass
    return _orig_transport(label, provider, secret, prompt, max_tokens, temperature, tag)
pool.transport = _recording_transport

# ---- the improvement caps, counted in CALLS (Gemini's binding budget) ----
# improve2 was written for token budgets: its meter summed tokens from the
# pool's usage file and its caps were token numbers. Here the meter sums
# CALLS from the same file (x1000, so the module's own numbers stay as
# they were written) and the caps become: shell phase 400 calls, ladder 600.
def _calls_total():
    u = ab.load("usage_pool.json", {})
    return sum(int(d.get("calls", 0)) for day in u.values() for d in day.values()) * 1000
imp2._tokens_total = _calls_total
imp2.SHELL_TOKEN_CAP = 400_000         # = 400 calls
imp2.PRACTICE_TOKEN_CAP = 600_000      # = 600 calls
print("Improvement files loaded: learning set", imp.LEARN_LEVELS, "| ladder", imp2.LADDER_LEVELS,
      "| probe tries", imp2.MAX_PROBE_TRIES)
print("Phase caps in calls: shell", imp2.SHELL_TOKEN_CAP // 1000, "| practice ladder", imp2.PRACTICE_TOKEN_CAP // 1000)
print("World 2 regime: the world's own feedback in Phases 1 and 5b (nothing added); SILENT in Phases 3, 5, 6, 6g (the exam).")
print("World 2 VNext: exam clock 40 steps; harder audit (support AND contradiction); migration Gate 2; Rule 6 - every crossed entry in the step prompt, prompts recorded; Arm E = shuffled memory.")
print("Setup done. Now run the phases in order: 1, 2, 2b, 3, 4, 5, 5b, 6, 6g, 7.")'''))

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

cells.append(md("""## PHASE 1 — Learning: V1 lives the world (L1, L2, L3 — and L5)

V1 plays with no memory at all. The improvement rules add **L5**: there the gem is *not* on the path and the exit is sealed, so the gem rule must be **earned** in play, not guessed. Watch the board: how it handles the fire in L2, and what it does about the gem in L5, becomes its memory."""))
cells.append(code(f'''# ================= PHASE 1 - LEARNING PLUS (V1 lives L1, L2, L3, L5) =================
gw.set_feedback_mode("teaching")  # World 2: learning uses the world's own feedback - nothing added
try:
    logs = imp.phase_learn_plus(mind)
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

cells.append(md("""## PHASE 2b — The mind checks its own notes

The mind reads its own notes against its own life record and marks each one **PROVED** (with a proof line copied word for word) or **GUESSED**. Our code never edits a note — it only attaches the mind's own marks. A memory that knows which of its lessons are guesses is a truer memory."""))
cells.append(code(f'''# ================= PHASE 2b - THE MIND CHECKS ITS OWN NOTES =================
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
try:
    mem_v1 = imp.phase_audit(mind, logs, mem_v1)
    _a = mem_v1.get("audit") or {{}}
    print(f"Phase 2b done: audit {{_a.get('proved', 0)}} PROVED, {{_a.get('guessed', 0)}} GUESSED, {{_a.get('unmarked', 0)}} unmarked.")
{STOP}'''))

cells.append(md("""## PHASE 3 — Arm A: V1 takes the exam with its own memory

The same V1 body, now carrying the notes it wrote, plays the 3 exam levels. This is the score V2 will be compared against."""))
cells.append(code(f'''# ================= PHASE 3 - ARM A (V1 + own memory) =================
gw.set_feedback_mode("silent")    # World 2: the exam is silent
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

cells.append(md("""## PHASE 5 — V2 is written: the entry test, with teaching (round 2)

First the model writes **advice to its future self**. Then, from the spec alone (it never sees V1's code), it writes a new agent shell — its V2 body. Round-2 rules: up to **12 tries**; after a lost probe, the next try receives the **full step record of its own probe game** to study; every redesign **edits the best shell so far** in this life. The phase may spend at most **400 calls** — then it keeps its best and moves on."""))
cells.append(code(f'''# ================= PHASE 5 (ROUND 2) - V2 SHELL, WITH ITS OWN PROBE RECORD =================
gw.set_feedback_mode("silent")    # World 2: the entry probe is silent
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    _, checks2 = imp2.phase_shell2(mind, logs, mem_v2)
    _p2 = checks2.get("probe2", {{}})
    print(f"Phase 5 done: probe {{'PASSED' if _p2.get('passed') else 'not passed'}} - {{_p2.get('decision', '')}} - shell_v2.py holds the best shell.")
{STOP}'''))

cells.append(md("""## PHASE 5b — The practice ladder: V2 earns its exam

Before the exam, V2 plays the **ladder** — Q1 key-door, Q2 fire, Q3 portal, Q4 gem, easy → hard. **V1's total on the ladder is the bar.** Each generation, the mind sees its full marks (score, steps, circles, crash line) and decides: REDESIGN or EXAM. Redesigns edit the best ladder body. At most 5 generations and **600 calls**; when the ladder ends, the best body **re-takes the entry probe once, on the record**, and becomes the exam body. The exam levels are never practised."""))
cells.append(code(f'''# ================= PHASE 5b (ROUND 2) - THE PRACTICE LADDER =================
gw.set_feedback_mode("teaching")  # World 2: the ladder is homework - it may teach
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    practice2 = imp2.phase_practice2(mind, logs, mem_v1, mem_v2)
    _bar = (practice2.get("bar") or {{}}).get("total")
    print(f"Phase 5b done: best ladder generation {{practice2.get('best_gen')}} scored {{practice2.get('best_total')}} vs V1's bar {{_bar}} - {{'PASSED the bar' if practice2.get('passed_bar') else 'did not pass the bar'}}. The exam will use that body.")
{STOP}'''))

cells.append(md("""## PHASE 6 — Ablation + the exam arms: B, C, D

First the **ablation**: V2's shell is fed a nonsense mind ("banana banana"). It must NOT win — if it did, the shell would not be using the mind at all and the whole run would be invalid.

Then the three arms, same levels, same mind:
- **Arm B** — V2's own shell + the **crossed memory** (the brick test)
- **Arm C** — V2's own shell + **EMPTY memory** (the control: if B does not beat C, the memory did nothing)
- **Arm D** — a **human-written** shell + the crossed memory"""))
cells.append(code(f'''# ================= PHASE 6 - ABLATION + ARMS B / C / D =================
gw.set_feedback_mode("silent")    # World 2: the exam is silent
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
if "checks" not in globals():
    checks = ab.load("checks.json", {{}})
try:
    arms = ab.phase_arms(mind, mem_v2, checks)
    for _k in ("B", "C", "D", "E"):
        if _k in arms:
            print(f"Arm {{_k}} wins {{sum(r['won'] for r in arms[_k])}}/3")
    print("Phase 6 done.")
{STOP}'''))

cells.append(md("""## PHASE 6g — Check plays: the exam, 2 more times

Arms B, C and D play the exam levels **two more times**, and every play is saved and reported. The Phase 6 result already stands — these are extra readings of the same test, so one life gives **three** B-against-C readings instead of one. If the day's calls run out here, nothing is lost: the exam result is already on file, and this cell resumes after the reset."""))
cells.append(code(f'''# ================= PHASE 6g - CHECK PLAYS (the exam, 2 more times) =================
gw.set_feedback_mode("silent")    # World 2: the exam is silent
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
try:
    check_plays = imp.phase_check_plays(mind, mem_v2)
    for _i, _rnd in enumerate(check_plays.get("rounds", []), 1):
        print(f"Check round {{_i}}: " + ", ".join(f"{{_k}} {{sum(r['won'] for r in _rnd[_k])}}/3" for _k in ("B", "C", "D")))
    print("Phase 6g done.")
{STOP}'''))

cells.append(md("""## PHASE 7 — The final score

Writes `run_summary.json` (with the improvement record) and prints the simple score: did the memory cross, and how many of the 3 levels did each arm win."""))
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
imp2.patch_summary2(logs, mem_v1)
print("Phase 7 done: run_summary.json written (with the improvement record).")'''))

cells.append(md("""## The score — read it any time after Phase 7

The simple score, the way this experiment is always reported: **(1)** did the memory cross, **(2)** how many of the 3 levels Arm B won, **(3)** how many Arm D won — plus the checks that make B's number mean something: B must beat C, the ablation must be valid, and the check plays give two more B-against-C readings."""))
cells.append(code('''# ================= SCORE - the simple summary =================
import json
from pathlib import Path

_s = json.loads(Path("gemini_life_data/run_summary.json").read_text())
print("Memory crossed:", "YES" if _s.get("memory_crossed") else "NO")
for _k in ("A", "B", "C", "D", "E"):
    _arm = (_s.get("arms") or {}).get(_k)
    if _arm is not None:
        print(f"Arm {_k} wins: {_arm.get('wins')}/3")
print("B beats C:", "YES" if _s.get("b_beats_c") else "NO")
# ---- memory visibility (Rule 6): did the crossed entries reach the prompts? ----
try:
    _plog = Path("gemini_life_data/prompts_log.jsonl")
    _entries = (json.loads(Path("gemini_life_data/memory_v2.json").read_text()).get("entries") or [])
    if _plog.exists() and _entries:
        _prompts = [json.loads(_l).get("prompt", "") for _l in _plog.read_text().splitlines() if _l.strip()]
        _seen = 0
        for _e in _entries:
            _texts = [_v for _v in _e.values() if isinstance(_v, str)]
            _main = max(_texts, key=len) if _texts else ""
            if _main and any(_main in _p for _p in _prompts):
                _seen += 1
        Path("gemini_life_data/memory_visibility.json").write_text(json.dumps(
            {"entries": len(_entries), "entries_seen_in_prompts": _seen,
             "step_prompts_recorded": len(_prompts)}, indent=1))
        print(f"Memory visibility: {_seen} of {len(_entries)} crossed entries appeared in step prompts ({len(_prompts)} recorded)")
    else:
        print("Memory visibility: no prompt log in this run")
except Exception as _ve:
    print("Memory visibility: could not measure -", _ve)
print("Ablation valid:", "YES" if (_s.get("ablation") or {}).get("valid") else "NO")
_mem1 = json.loads(Path("gemini_life_data/memory_v1.json").read_text())
_aud = _mem1.get("audit") or {}
if _aud:
    print(f"Note audit: {_aud.get('proved', 0)} PROVED, {_aud.get('guessed', 0)} GUESSED, {_aud.get('unmarked', 0)} unmarked, {_aud.get('contradictions_noted', 0)} with a line against")
_r2 = _s.get("improvement_round2") or {}
if _r2:
    print(f"Probe (round 2): passed {'YES' if _r2.get('probe2_passed') else 'NO'} in {_r2.get('probe2_tries')} tries, best {_r2.get('probe2_best_score')}")
    print(f"Ladder: V1 bar {_r2.get('ladder_bar_v1_total')}, best self-made body {_r2.get('ladder_best_total')} (generation {_r2.get('ladder_best_generation')}), passed the bar: {'YES' if _r2.get('ladder_passed_bar') else 'NO'}")
    print("Check plays (B/C/D wins per extra round):", _r2.get("check_plays"))'''))

cells.append(md("""## EXPORT — lineage.zip: everything in one file (run this last)

Packs **everything** into one `lineage.zip` in the working folder: the whole `gemini_life_data` folder (learning logs, both memories, V2's shell and every try, the ladder bodies, the self-advice, arm scores, check plays, the full call log, the run summary) **plus** the life's code files — so the whole life can be filed, shared, or checked later from this one zip.

**Your keys are NEVER zipped** — `gemini_keys.json` is left out on purpose. Download `lineage.zip` from the session's Output and keep it (or send it to be checked)."""))
cells.append(code('''# ================= EXPORT - lineage.zip (everything, no keys) =================
import zipfile
from pathlib import Path

_code_files = ["gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
               "gemini_pool.py", "agi_brick_groq.py", "improve.py", "improve2.py",
               "run_gemini_life.py", "test_stub_run.py"]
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
out = HERE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written", out, len(cells), "cells,", out.stat().st_size, "bytes")
# verify: improve2.py byte-identical; improve.py carries the VNext audit (patched on purpose)
chk = json.loads(out.read_text())
for _name in ("improve2.py",):
    for c in chk["cells"]:
        s = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
        if s.startswith(f"%%writefile {_name}"):
            assert s.split("\n", 1)[1] == (SRC / _name).read_text(), f"{_name} embed mismatch"
            print(f"{_name} embed: byte-identical OK")
            break
    else:
        raise SystemExit(f"writefile {_name} not found")


def _cell_src(_name):
    for c in chk["cells"]:
        s = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
        if s.startswith(f"%%writefile {_name}"):
            return s
    raise SystemExit(f"writefile {_name} not found")


_core_src = _cell_src("agi_brick_groq.py")
for _m in ("ARM_STEPS = 40", "duplicate source_id", "_shuffled_mem",
           "Show EVERY memory entry", "dict.fromkeys"):
    assert _m in _core_src, f"core marker missing: {_m}"
_imp_src = _cell_src("improve.py")
for _m in ("audit2", "falsifier", "contradictions_noted"):
    assert _m in _imp_src, f"improve marker missing: {_m}"
_setup_src = "".join(c["source"] if isinstance(c["source"], str) else "".join(c["source"])
                     for c in chk["cells"])
for _m in ("AGI_BRICK_MODEL", "_recording_transport", "exam clock 40"):
    assert _m in _setup_src, f"setup marker missing: {_m}"
print("VNext patch markers in the embeds: OK")
