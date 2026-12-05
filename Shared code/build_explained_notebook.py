"""Build AGI_Brick_Life_PHASES_EXPLAINED.ipynb from the delivered PHASES notebook.

Same life, same code files, same phases. Changes are only about SEEING:
- a teaching title + map,
- a plain-English box before each step (WHAT HAPPENS / WHAT LOADS / FROM WHERE),
- Phase 3 rewritten OPENLY (the MemoryAgent loading line visible in the cell),
- a no-cost PEEK cell after Phase 5 that loads shell_v2.py in the open,
- Phase 6 split into 6a-6f with the real loading lines inside the cells
  (_load_shell -> create_agent -> run_episode), same bookkeeping as phase_arms:
  ablation in checks.json, arms saved per arm in arms.json, finished work skipped.
"""
import copy as _copy
import json
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "AGI_Brick_Life_PHASES_on_Kaggle.ipynb"
DST = HERE / "AGI_Brick_Life_PHASES_EXPLAINED.ipynb"

nb = json.loads(SRC.read_text())
cells = nb["cells"]

# templates for new cells (same shape as existing ones)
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


TITLE = """# AGI Brick — the WINNING life, in PHASES — EXPLAINED edition

**Same life, same code, same phases as the runner.** The only difference: everything is opened up, so you can see **WHAT loads, FROM WHERE, and WHAT HAPPENS** in every step.

**How to read this notebook:** before each code cell there is a short grey box. In **Phase 3** and **Phase 6** the loading lines are written openly inside the cells themselves — nothing hides inside a function call.

**The whole journey on one line:**
Step 1 keys → Step 2 install → Step 3 the code files are written → Step 4 the board → Step 5 Setup loads **the mind** → Phase 1 V1 learns → Phase 2 V1 writes its memory → Phase 3 Arm A (V1 + its memory) → Phase 4 the memory **crosses** → Phase 5 the mind **writes V2** → Phase 6 the exam (ablation + B / C / D) → Phase 7 the score → EXPORT the zip."""

MAP_MD = """### The 8 code files written in Step 3 — what lives in each

| File | What it is |
|---|---|
| `gridworld.py` | **The world** — the levels, the fire, the shield, the gem, the doors. Its rules are hidden from the mind. |
| `agents.py` | **V1's body** — the first player: how V1 sees the world and picks its moves. |
| `memory_agent.py` | **V1's notebook** — the memory store V1 writes its notes into, and the exam player for Arm A. |
| `mind_pool.py` | **The doors** — your Groq keys, used one at a time until each day's budget is spent. |
| `agi_brick_groq.py` | **The director** — the phase functions: learning, notes, migration, shell design, arms, score. |
| `run_api_life.py` | The starter that runs all phases in order (the notebook does the same, phase by phase). |
| `test_stub_run.py` / `test_pool_run.py` | Testers — they check the plumbing with a fake mind. Not used in a real run. |

**One file is NOT in this list: `shell_v2.py` — V2's body.** Nobody writes it in Step 3. The mind writes it itself, later, in Phase 5."""

SETUP_MD = """### Step 5 — Setup: THE MIND LOADS HERE
- **WHAT HAPPENS:** the pool is built from your keys, and every later phase is pointed at it.
- **WHAT LOADS:** `keys.json` (written in Step 1) → one **door** per key, all serving the same mind, gpt-oss-120b.
- **ALSO SET HERE:** every phase saves into the folder `agi_brick_pool_data/`, and every game in every phase is played through the visual board, so you can watch."""

RESUME_MD = """### RESUME — only when continuing an old life
- **WHAT LOADS:** if you uploaded a `lineage.zip` from an earlier session, this cell unpacks it — the whole `agi_brick_pool_data/` folder comes back, and finished phases will skip themselves.
- **No zip?** It prints a fresh-start line and does nothing. That is correct for a new life."""

P1_MD = """## PHASE 1 — Learning: V1 lives the world
- **WHAT LOADS:** **V1's body** — the `MemoryAgent` from `memory_agent.py`, with an **empty** memory store. It knows nothing yet.
- **WHAT HAPPENS:** V1 plays L1, L2, L3. It may die (the fire on L2 is the famous one) and retry. Every step — what it saw, what it did, what the world answered — is recorded.
- **SAVED:** `learning_logs.json` — the life record. Everything later is built from this file."""

P2_MD = """## PHASE 2 — Notes: V1 writes its memory (Gate 1)
- **WHAT LOADS:** `learning_logs.json` — the life record from Phase 1.
- **WHAT HAPPENS:** the mind reads its own life and writes its **notes** — the rules it believes the world follows (fire, shield, keys, doors, gem) — plus the store of hard facts. A gate checks the notes are complete and grounded in the record.
- **SAVED:** `memory_v1.json` — V1's memory, in V1's format."""

P3_MD = """## PHASE 3 — Arm A: V1 takes the exam with its own memory
- **WHAT LOADS — openly, in the cell below:** V1's body (`MemoryAgent`) is built with **V1's own notes** and the fact store rebuilt from the learning logs. The loading line is written in the cell, not hidden in a function.
- **WHAT HAPPENS:** the exam — L1, L2, L3, one try each, 80 steps at most.
- **SAVED:** `arm_a.json`. Arm A is the baseline: what the original V1 scores with its memory."""

P3_CODE = """# ================= PHASE 3 - ARM A (V1 + own memory), OPENED =================
# WHAT LOADS IN THIS CELL:
#   - memory_v1.json     -> V1's notes (only if this session forgot them)
#   - learning_logs.json -> to rebuild the fact store (only if forgotten)
#   - V1's BODY: the MemoryAgent class from memory_agent.py (written in Step 3)
# The player is built OPENLY in the loop below:
#   MemoryAgent(mind, notes, store, level)
if "logs" not in globals():
    logs = ab.load("learning_logs.json", [])
if "mem_v1" not in globals():
    mem_v1 = ab.load("memory_v1.json")
if (ab.OUT / "arm_a.json").exists():
    arm_a = ab.load("arm_a.json")
    print(f"Arm A already done: wins {sum(r['won'] for r in arm_a)}/3")
else:
    try:
        store = ab.store_from_logs(logs)
        arm_a = []
        for lv in ab.LEVELS:
            mind.default_tag = "step"
            agent = ab.MemoryAgent(mind.model_fn, mem_v1["notes"], store, lv)   # <-- V1 LOADS HERE
            ep = ab.run_episode(lv, agent, ab.ARM_STEPS)
            arm_a.append({k: ep[k] for k in ("level", "won", "died", "score", "steps", "pickups", "crash")})
            print(f"[arm A] {lv}: {'WON' if ep['won'] else 'lost'} ({ep['score']})")
        ab.save("arm_a.json", arm_a)
        print(f"Phase 3 done: Arm A wins {sum(r['won'] for r in arm_a)}/3.")
    except ab.BudgetExhausted as e:
        print(f"\\nSTOPPED CLEANLY: {e}")
        print("Everything done so far is saved. Re-run THIS phase cell tomorrow - it resumes.")"""

P4_MD = """## PHASE 4 — Migration: the memory crosses
- **WHAT LOADS:** `memory_v1.json` — V1's memory.
- **WHAT HAPPENS:** the mind **designs a new memory format of its own** and moves every note and every fact into it, itself, in one call. Our code does not move anything — it only **checks**: every entry present, every evidence quote word-for-word exact.
- **SAVED:** `memory_v2.json` — the crossed memory — and the verdict (PASS / FAIL) in `checks.json`.
- This crossing, checked word for word, is the heart of the brick."""

P5_MD = """## PHASE 5 — V2 is written: the mind designs its own new body
- **WHAT LOADS:** the life record, the mind's **own advice to itself**, and the crossed memory. (Never V1's code — V2 must be the mind's own work.)
- **WHAT HAPPENS:** the mind writes a shell — `shell_try1.py`, `shell_try2.py`, … Each try is **loaded from its file** and tested: first a smoke test (does it run, does it really call the mind), then the entry probe on L1. The first shell that passes becomes **`shell_v2.py`**.
- **SAVED:** `shell_v2.py` — V2's body — plus every try, and the probe record in `checks.json`."""

P5_PEEK = """# ================= SEE THE LOADING - what Phase 5 made =================
# _load_shell reads shell_v2.py and runs it as a module. No mind call, no cost.
# This is the SAME loading Phase 6 performs before every exam game.
mod = ab._load_shell(ab.OUT / "shell_v2.py")
print("Loaded the module inside shell_v2.py")
print("  has Agent class:  ", hasattr(mod, "Agent"))
print("  has create_agent: ", hasattr(mod, "create_agent"))
print("Phase 6 builds every player with one line: create_agent(mind, memory).")
print("Only the mind and the memory handed in ever change.")"""

P6_INTRO = """## PHASE 6 — The exam arms, opened cell by cell
In the runner notebook this whole phase is one call. Here it is split into **6a → 6f**, and the loading lines are written openly in the cells. The order matters: run them in order.

Every player in this phase is built by the **same two lines**:
1. `_load_shell(file)` — read a shell file and run it as a module.
2. `create_agent(mind, memory)` — build the player from that shell, the given mind, and the given memory.

Only two things ever change between arms: **which shell file** and **which memory**."""

P6A_MD = """### Phase 6a — Load the saved state
Loads the crossed memory and the checks from the data folder (only if this session forgot them) and prepares the arms record. Nothing plays yet."""

P6A_CODE = """# ================= PHASE 6a - LOAD THE SAVED STATE =================
# WHAT LOADS: the crossed memory (memory_v2.json) and the checks (checks.json)
# from the data folder - only if this session has forgotten them.
if "mem_v2" not in globals():
    mem_v2 = ab.load("memory_v2.json")
if "checks" not in globals():
    checks = ab.load("checks.json", {})
arms = ab.load("arms.json", {})
shell_file = ab.OUT / "shell_v2.py"     # V2's body - the file the mind wrote in Phase 5
mind.default_tag = "step2"              # exam calls are counted under this tag
print("Loaded: crossed memory,", len(mem_v2.get("entries", [])), "entries")
print("Arms already finished:", sorted(arms.keys()) or "none")
print("V2 shell file:", shell_file)"""

P6B_MD = """### Phase 6b — The human shell (Arm D's body)
Our one prewritten shell lives as **text** inside `agi_brick_groq.py`. This cell writes it out to `reference_shell.py`, so it can be loaded in exactly the same way as V2's shell."""

P6B_CODE = """# ================= PHASE 6b - THE HUMAN SHELL (Arm D's body) =================
# REFERENCE_SHELL is a block of text inside agi_brick_groq.py - our shell.
# Writing it out to a file lets Phase 6f load it exactly like shell_v2.py.
ref_file = ab.OUT / "reference_shell.py"
ref_file.write_text(ab.REFERENCE_SHELL)
print("Human shell written to:", ref_file)"""

P6C_MD = """### Phase 6c — Ablation: V2's shell + a NONSENSE mind
The honesty test. V2's shell is loaded and built with a mind that only ever answers "banana". If that player still wins, the shell is secretly a bot that ignores the mind — and the whole run is **invalid**."""

P6C_CODE = """# ================= PHASE 6c - ABLATION (V2 shell + nonsense mind) =================
# THE LOADING, OPENLY:
#   1) _load_shell reads shell_v2.py and runs it as a module
#   2) create_agent builds the player - with a mind that only says "banana"
#   3) run_episode plays L1 with that player
import copy
if "ablation" in checks:
    print("Ablation already done:", checks["ablation"])
else:
    try:
        mod = ab._load_shell(shell_file)                                            # 1) LOAD V2's body
        agent = mod.create_agent(lambda p, **kw: "banana banana banana",
                                 copy.deepcopy(mem_v2))                             # 2) BUILD, nonsense mind
        ep = ab.run_episode("L1", agent, ab.ARM_STEPS)                              # 3) PLAY
        checks["ablation"] = {"ran": True, "valid": not ep["won"], "score": ep["score"]}
    except Exception as e:
        checks["ablation"] = {"ran": True, "valid": False, "score": None, "note": ab.crash_complaint(e)}
    ab.save("checks.json", checks)
    print("Ablation:", checks["ablation"])
    print("VALID - the nonsense mind did not win" if checks["ablation"]["valid"] else "INVALID - the nonsense mind WON?!")"""


def arm_md(name, title, memory_desc):
    return f"""### Phase 6{name} — Arm {name}: {title}
The loading is written openly in the cell: the shell file is loaded, the player is built with {memory_desc}, and each level is played. Finished arms skip themselves."""


def arm_code(name, shell_expr, mem_expr, mem_label):
    return f"""# ================= PHASE 6 - ARM {name} =================
# THE LOADING, OPENLY, for each level:
#   1) _load_shell reads the shell file and runs it as a module
#   2) create_agent builds the player: the REAL mind + {mem_label}
#   3) run_episode plays the level with that player
import copy
if "{name}" in arms:
    print(f"Arm {name} already done: wins {{sum(r['won'] for r in arms['{name}'])}}/3")
else:
    try:
        results = []
        for lv in ab.LEVELS:
            mod = ab._load_shell({shell_expr})                                   # 1) LOAD
            agent = mod.create_agent(mind.model_fn, copy.deepcopy({mem_expr}))   # 2) BUILD
            ep = ab.run_episode(lv, agent, ab.ARM_STEPS)                         # 3) PLAY
            results.append({{k: ep[k] for k in ("level", "won", "died", "score", "steps", "pickups", "crash")}})
            print(f"  {name} {{lv}}: {{'WON' if ep['won'] else 'lost'}} ({{ep['score']}})")
        arms["{name}"] = results
        ab.save("arms.json", arms)
        print(f"Arm {name} wins {{sum(r['won'] for r in results)}}/3 - saved.")
    except ab.BudgetExhausted as e:
        print(f"\\nSTOPPED CLEANLY: {{e}}")
        print("Finished arms stay saved. Re-run THIS cell tomorrow - it resumes.")"""


P6D_MD = arm_md("d", "B — V2's shell + CROSSED memory", "the **crossed memory**")
P6D_CODE = arm_code("B", "shell_file", "mem_v2", "the CROSSED memory (memory_v2.json)")
P6E_MD = arm_md("e", "C — V2's shell + EMPTY memory", "an **empty memory**")
P6E_CODE = arm_code("C", "shell_file", "ab.EMPTY_MEMV2", "an EMPTY memory - the control")
P6F_MD = arm_md("f", "D — the HUMAN shell + CROSSED memory", "the **crossed memory**")
P6F_CODE = arm_code("D", "ref_file", "mem_v2", "the CROSSED memory (memory_v2.json)")
# Arm D needs ref_file: guard inside its cell
P6F_CODE = P6F_CODE.replace(
    'import copy\n',
    'import copy\nassert "ref_file" in globals(), "Run Phase 6b first - it writes reference_shell.py."\n')

P7_MD = """## PHASE 7 — The final score
- **WHAT LOADS:** every saved result file — the learning logs, both memories, Arm A, the arms, the checks (anything this session forgot is read back from the folder).
- **WHAT HAPPENS:** the simple score is counted and written out.
- **SAVED:** `run_summary.json` — the one file that holds the whole life's verdict."""

EXPORT_MD = """### EXPORT — take the whole life home
- **WHAT HAPPENS:** everything — the data folder plus the 8 code files — is packed into **`lineage.zip`**. Download it before you close Kaggle; it is the one sure copy of the run.
- **SAFETY, CHECKED IN THE CELL:** `keys.json` is **never** inside the zip — the cell asserts it."""

out = []
i = 0
while i < len(cells):
    c = cells[i]
    s = src_of(c)
    first = s.strip().splitlines()[0] if s.strip() else ""
    if i == 0 and c["cell_type"] == "markdown":
        out.append(md(TITLE))
        i += 1
        continue
    if first.startswith("## Step 3 — The life code"):
        out.append(c)
        out.append(md(MAP_MD))
        i += 1
        continue
    if first.startswith("# ================= SETUP"):
        out.append(md(SETUP_MD))
        out.append(c)
        i += 1
        continue
    if first.startswith("# ================= RESUME"):
        out.append(md(RESUME_MD))
        out.append(c)
        i += 1
        continue
    if first.startswith("# ================= PHASE 1"):
        out.append(md(P1_MD))
        out.append(c)
        i += 1
        continue
    if first.startswith("# ================= PHASE 2"):
        out.append(md(P2_MD))
        out.append(c)
        i += 1
        continue
    if first.startswith("# ================= PHASE 3"):
        out.append(md(P3_MD))
        out.append(code(P3_CODE))
        i += 1
        continue
    if first.startswith("# ================= PHASE 4"):
        out.append(md(P4_MD))
        out.append(c)
        i += 1
        continue
    if first.startswith("# ================= PHASE 5"):
        out.append(md(P5_MD))
        out.append(c)
        out.append(code(P5_PEEK))
        i += 1
        continue
    if first.startswith("# ================= PHASE 6"):
        out.append(md(P6_INTRO))
        out.append(md(P6A_MD))
        out.append(code(P6A_CODE))
        out.append(md(P6B_MD))
        out.append(code(P6B_CODE))
        out.append(md(P6C_MD))
        out.append(code(P6C_CODE))
        out.append(md(P6D_MD))
        out.append(code(P6D_CODE))
        out.append(md(P6E_MD))
        out.append(code(P6E_CODE))
        out.append(md(P6F_MD))
        out.append(code(P6F_CODE))
        i += 1
        continue
    if first.startswith("# ================= PHASE 7"):
        out.append(md(P7_MD))
        out.append(c)
        i += 1
        continue
    if first.startswith("# ================= EXPORT"):
        out.append(md(EXPORT_MD))
        out.append(c)
        i += 1
        continue
    out.append(c)
    i += 1

nb["cells"] = out
DST.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written:", DST.name, "| cells:", len(out), "(was", len(cells), ")")
