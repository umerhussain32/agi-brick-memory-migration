"""Builds AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb (World 2 VNext, Life 2).

The VNext book PLUS the Life 2 machinery fixes (the exam itself is
unchanged - silence, clock 40, same levels and arms - so the World 2 count
continues): the audit's falsifier is tried against the record
(vnext_patches.patch_audit, v3), SHELL_SPEC Rule 7 requires each step's
thinking to name the entry it acts on (patch_core), the entry probe gains
the cross-mechanic gate (vnext_patches.patch_improve2), the Setup recorder
logs prompts AND replies, and the score cell reports the in-play memory
marks alongside visibility. Life 10 adds Step 1 of the B-beats-C plan
(vnext_patches.patch_learn_full_budget): learning plays the full
attempt budget on every level - no stop at the first win; learning-side
only, the exam is unchanged. Life 11 adds Step 3
(vnext_patches.patch_action_line): every memory note must carry a
mind-written action line ("when you see X, do Y") - Gate 1 drops a
note without one, Gate 2 checks the line crossed word for word;
notes/migration-side only, the exam is unchanged.
Run: python3 build_gemini_vnext2_notebook.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "groq_life"
live = json.loads((HERE / "AGI_Brick_Life_LIVE_on_Kaggle.ipynb").read_text())
lc = live["cells"]  # 5 step-3 md, 14 board md, 15 board code are reused

WORLD2_BLOCK = '\n# ================= WORLD 2 (CLOSED-BOOK) FEEDBACK REGIME =================\n# "teaching": the world\'s ORIGINAL feedback, exactly as World 1 - nothing\n# added, nothing removed. (Signs were tried in one run on 2026-11-27 and\n# ruled out by Umer the same day: added teaching is not in the AGI brick.)\n# "silent": the exam regime - the world acts but does not teach. Pickups\n# are unnamed, a shielded ember step is a plain move, death gives no\n# reason. Identical for every arm; only the memory a player carries in\n# can differ.\nFEEDBACK_MODE = "teaching"\n\n\ndef set_feedback_mode(mode):\n    global FEEDBACK_MODE\n    assert mode in ("teaching", "silent")\n    FEEDBACK_MODE = mode\n\n\ndef _silence(fb):\n    if fb.startswith("The ") and " key opens the " in fb:\n        return "Something opens."\n    if fb.startswith("The ") and " door is locked" in fb:\n        return "It will not open."\n    if fb.startswith("You picked up the "):\n        return "You picked up something."\n    if fb in ("You picked up a shield orb. It feels warm-proof.",\n              "You picked up a shining gem."):\n        return "You picked up something."\n    if fb == "The ember floor burns you. You die.":\n        return "The play ends."\n    if fb == "Your shield orb absorbs the ember heat. You are safe.":\n        return "You move."\n    if fb == "A portal whisks you to another place.":\n        return "You move."\n    if fb == "The exit is sealed by a gem-shaped lock.":\n        return "It will not open."\n    if fb == "You reached the exit. Level complete!":\n        return "Level complete."\n    return fb\n\n\ndef _feedback_out(world):\n    if FEEDBACK_MODE == "silent":\n        return _silence(world.feedback)\n    return world.feedback\n\n'
_INTRO_TEXT = '# AGI Brick — Life on Gemini (World 2 VNEXT, Life 2: the falsifier tried, memory used in play, the cross-mechanic probe)\n\n*One mind (Gemini 3.5 Flash-Lite, frozen weights) lives a life in a hidden-rule grid world, writes its memory, audits it, writes its OWN next body (V2), carries its memory across, and is tested — in a SILENT exam, under a 40-step clock.*\n\n**World 2 conditions (declared before Life 1, unchanged for Life 2).** In the exam (Phases 3, 5, 6, 6g) the world acts but does not teach. The exam clock is **40 steps**. Our code sets the questions and checks the form; the mind supplies every answer. **Arm E** plays with shuffled memory as a control. The weights never change. Nothing about the world is told to the mind.\n\n**Life 2 fixes (the machinery, not the test — the exam is unchanged, so the World 2 count continues).** Life 1\'s notes were soft — one even repeated the false "matching doors" rule — and the audit\'s contradiction hunt came back empty. So: (1) **the falsifier is tried** — for each rule the mind names what would prove it wrong, then must search its record for that event and report the exact line or its absence; a claim too soft to have a falsifier stays GUESSED. (2) **Rule 7** — in each step\'s thinking the mind names the memory entry it is acting on, or says "no entry applies", and notes which entry a surprise proved wrong; the step replies are recorded and the score reports the marks. (3) **The cross-mechanic probe** — a shell that wins the entry probe must also survive Q1–Q4 (door, fire, portal, gem) without crashing before it may become the exam body.\n\n**Life 4 fixes (machinery again - the exam is still unchanged, so the count continues).** (1) **The rate-limit trap is fixed:** a 429 whose wording mentions the daily limit no longer closes a door for the whole day - Google sends that wording for short bursts too, and it cost Lives 2 and 3 whole phases. The door now rests for 90 seconds; a truly spent day still stops the run. (2) **Arm E is fully wrong now:** Lives 1-3 shuffled only the longest field of each entry, so true quotes stayed in place and the E memory was half-true; now the whole content of each entry moves to the next entry. (3) **Marks per arm:** step records are tagged by arm, so the score reports in-play marks for B, C, D and E separately, not one mixed total.\n\n**Life 8 change (the measuring, not the test — Umer\'s order, 2026-12-02).** One play per level is a coin toss: C twice won L2 by stepping on the orb by luck, and one wandering play could sink B. So from Life 8, **Arms B and C each play every exam level 3 times** — wins of 9, not of 3 — and B beats C compares those totals. The world, the silence, the 40-step clock and the levels are exactly as before; A, D and E still play once per level. Luck cancels; the real edge, if it is there, shows life after life.\n\n**Life 10 change (Step 1 of the B-beats-C plan — Umer\'s decision, 2026-12-03; Steps 3 and 2 come in later lives, one at a time).** The diagnosis of all 17 filed lives found the gem\'s use in the memory of NO life: learning stopped at the first win, and a winning path never lives the events it skips — the sealed exit tried without the gem among them. So from Life 10, **learning plays the full attempt budget on every level** — attempts continue after a win until the budget is used, and every episode is logged exactly as before. Learning-side only: the world, the exam, the silence, the 40-step clock and Arm C are exactly as before, so the World 2 count continues.\n\n**Life 11 change (Step 3 of the B-beats-C plan — the second of the three steps, in the order Umer set: 1, then 3, then 2).** The diagnosis also found memory present and cited in play, yet not steering it: a rule can be admired and ignored. So from Life 11, **every memory note must also carry an action line** — one order the mind writes for its future self, in the form "when you see X, do Y". Gate 1 drops a note that has no action line; Gate 2 checks the line crossed into the V2 entry word for word, exactly like the evidence quote and the audit mark. Our code checks only that the line is there and in form — never what it says; the words are the mind\'s own. Notes and migration only: the world, the exam, the silence, the 40-step clock and Arm C are exactly as before, so the World 2 count continues.\n\n**How to run:** run the cells from the top, in order (or *Run All*). Each phase saves its work — if a run stops, run the notebook again and finished phases are skipped. The last cells show the simple score and pack `lineage.zip`.\n\n**Simple score:** did the memory cross? · Arm A / D / E wins of 3 · Arm B / C wins of 9 (3 plays per level) · B beats C?'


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
        body = vnext_patches.patch_learn_full_budget(body)
        body = vnext_patches.patch_action_line(body)
    if name == "improve.py":
        import vnext_patches
        body = vnext_patches.patch_audit(body)
        body = vnext_patches.patch_learn_plus(body)
        body = vnext_patches.patch_check_tags(body)
    if name == "improve2.py":
        import vnext_patches
        body = vnext_patches.patch_improve2(body)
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

# ---- record the step prompts AND replies (Rule 6 visibility + Rule 7 in-play marks) ----
import json as _json
_orig_transport = pool.transport
def _recording_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
    _out = _orig_transport(label, provider, secret, prompt, max_tokens, temperature, tag)
    try:
        if tag.startswith("step"):
            with open(OUT / "prompts_log.jsonl", "a") as _f:
                _f.write(_json.dumps({"tag": tag, "prompt": prompt, "reply": _out if isinstance(_out, str) else str(_out)}) + "\\n")
    except Exception:
        pass
    return _out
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
print("Life 2 fixes: the falsifier is tried against the record; Rule 7 - each step names the entry it acts on; the probe must survive all four mechanics (Q1-Q4) without crashing.")
print("Life 4 fixes: a daily-wording 429 now rests a door for 90 seconds instead of closing it for the day (that trap cost Lives 2-3 whole phases); Arm E shuffles each entry's WHOLE content, not just its longest field; in-play marks are reported per arm.")
print("Life 4 fix 4: the audit falsifier must aim at the claim's weak spot (a specific rival event, not a bare negation), and a PROVED mark must show the record line closest to that event.")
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

V1 turns its life into written notes — the rules it learned, each with one line of the world's feedback copied **word for word** as proof. Gate 1 drops any note whose quote is not an exact copy. **Life 11 (Step 3):** every note must also carry an **action line** — one order in the form "when you see X, do Y", written by the mind for its future self. Gate 1 drops a note with no action line; Phase 4's Gate 2 checks the line crossed word for word."""))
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
            print(f"Arm {{_k}} wins {{sum(r['won'] for r in arms[_k])}}/{{len(arms[_k])}}")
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
        _n = len(_arm.get('scores') or [])
        print(f"Arm {_k} wins: {_arm.get('wins')}/{_n}")
        if _k in ("B", "C") and _arm.get('levels') and _arm.get('wons'):
            for _lv in ("L1", "L2", "L3"):
                _idx = [i for i, x in enumerate(_arm['levels']) if x == _lv]
                if _idx:
                    print(f"  {_k} {_lv}: {sum(1 for i in _idx if _arm['wons'][i])} of {len(_idx)} plays won")
print("B beats C:", "YES" if _s.get("B_beats_C") else "NO")
for _k in ("A", "B", "C", "D", "E"):
    if (_s.get("arms") or {}).get(_k) is None:
        print(f"Arm {_k} wins: MISSING - this arm has no scores in the summary")
if _s.get("arm_a_cut"):
    print(f"Arm A was CUT by the budget after {_s.get('arm_a_levels_played')}/3 levels - the unplayed levels are marked cut, not scored")
if _s.get("learning_cut"):
    print("Learning was CUT by the budget - some levels were never played, so this life's memory is thinner than a full life's")
# ---- memory visibility (Rule 6): did the crossed entries reach the prompts? ----
try:
    _plog = Path("gemini_life_data/prompts_log.jsonl")
    _entries = (json.loads(Path("gemini_life_data/memory_v2.json").read_text()).get("entries") or [])
    if _plog.exists() and _entries:
        _recs = [json.loads(_l) for _l in _plog.read_text().splitlines() if _l.strip()]
        _prompts = [_r.get("prompt", "") for _r in _recs]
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
        _ids = [str(_e.get("source_id", "")) for _e in _entries]
        # Replies are stored as lists of text parts, not plain strings — join them first (Life 2 crashed here: .lower() on a list).
        def _txt(_v):
            return " ".join(str(_x) for _x in _v) if isinstance(_v, list) else str(_v or "")
        def _is_marked(_x):
            return "no entry" in _x.lower() or any(_i and _i in _x for _i in _ids)
        # Life 4: marks are counted PER ARM (tags step2-B / step2-C / ...)
        # as well as in total - Lives 1-3 could only give one mixed total.
        _by_arm = {}
        for _arm in ("B", "C", "D", "E"):
            _rs = [_txt(_r.get("reply", "")) for _r in _recs if _r.get("tag") == f"step2-{_arm}"]
            if _rs:
                _by_arm[_arm] = {"marked": sum(1 for _x in _rs if _is_marked(_x)),
                                 "replies": len(_rs)}
        _replies = [_txt(_r.get("reply", "")) for _r in _recs if str(_r.get("tag", "")).startswith("step2")]
        _marked = sum(1 for _r in _replies if _is_marked(_r))
        print(f"In-play memory marks: {_marked} of {len(_replies)} V2 step replies named an entry or said none applies")
        for _arm, _d in _by_arm.items():
            print(f"  arm {_arm}: {_d['marked']} of {_d['replies']} step replies marked")
        _vis = json.loads(Path("gemini_life_data/memory_visibility.json").read_text())
        _vis["in_play_marks"] = _marked
        _vis["step_replies_recorded"] = len(_replies)
        _vis["in_play_marks_by_arm"] = _by_arm
        Path("gemini_life_data/memory_visibility.json").write_text(json.dumps(_vis, indent=1))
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
out = HERE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written", out, len(cells), "cells,", out.stat().st_size, "bytes")
# verify: the patched embeds carry their markers (core, improve.py, improve2.py - all patched on purpose)
chk = json.loads(out.read_text())
for _name in ():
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


_imp2_src = _cell_src("improve2.py")
for _m in ("q_gate", "cross-mechanic gate passed"):
    assert _m in _imp2_src, f"improve2 marker missing: {_m}"
assert "while attempts < LEARN_ATTEMPTS:" in _core_src, "Step 1 marker missing: full-budget loop"
assert "and not won" not in _core_src, "Step 1: the old stop-at-first-win condition survived the patch"
print("Step 1 markers in the embeds: OK (learning plays the full attempt budget)")
for _m in ('"action": "one ORDER for your future self',
           'act.lower().startswith("when")',
           '"action": act,',
           "its action line was not carried into its entry",
           "that action line must also appear WORD FOR WORD"):
    assert _m in _core_src, f"Step 3 marker missing: {_m}"
print("Step 3 markers in the embeds: OK (every note carries an action line; Gate 2 checks it crossed)")
assert "falsifier_found" in _imp_src, "audit v3 marker missing"
assert "closest_line" in _imp_src, "fix 4 marker missing"
assert "no entry applies" in _core_src, "Rule 7 marker missing"
print("Life 2 patch markers in the embeds: OK")
