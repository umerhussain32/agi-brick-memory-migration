"""Forks build_gemini_vnext2_notebook.py into build_groq_vnext2_notebook.py.

The Groq copy of the World 2 VNext2 book: same exam, same machinery
(silence, clock 40, audit v3 + fix 4, Gate 2, Rules 6-7, Arm E whole
bundle, Q gate, per-arm marks) - but the mind behind the doors is the
Groq pool (PoolMind, token budgets, gpt-oss-120b), exactly as the
earlier Groq lives ran. The Gemini original is NOT touched.
"""
import pathlib

HERE = pathlib.Path("/home/hatch/workspace/research/memory-migration")
src = (HERE / "build_gemini_vnext2_notebook.py").read_text()

REPLACEMENTS = [
    # ---- identity ----
    ("AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb",
     "AGI_Brick_Life_GROQ_WORLD2_VNEXT2_on_Kaggle.ipynb"),
    ("build_gemini_vnext2_notebook.py", "build_groq_vnext2_notebook.py"),
    ("(World 2 VNext, Life 2).", "(World 2 VNext design, Groq mind)."),
    # ---- intro text ----
    ("# AGI Brick — Life on Gemini (World 2 VNEXT, Life 2: the falsifier tried, memory used in play, the cross-mechanic probe)",
     "# AGI Brick — Life on Groq (World 2 VNEXT: the falsifier tried, memory used in play, the cross-mechanic probe)"),
    ("*One mind (Gemini 3.5 Flash-Lite, frozen weights)",
     "*One mind (Groq gpt-oss-120b, frozen weights)"),
    ("**World 2 conditions (declared before Life 1, unchanged for Life 2).**",
     "**World 2 conditions (declared before Life 1, unchanged).**"),
    ("a 429 whose wording mentions the daily limit no longer closes a door for the whole day - Google sends that wording for short bursts too, and it cost Lives 2 and 3 whole phases. The door now rests for 90 seconds; a truly spent day still stops the run.",
     "on the Gemini pool, a daily-wording 429 rests a door for 90 seconds instead of closing it for the day (this Groq pool keeps its per-door token budget, as the earlier Groq lives ran)."),
    # ---- keys step ----
    ("Paste your AI Studio API keys between the quotes. Each key is a **door**; keys from *different projects* each bring their own 500 calls a day. The values are written to `gemini_keys.json` in this session only and are **never printed**.",
     "Paste your Groq API keys between the quotes. Each key is a **door** with its own daily token budget. The values are written to `keys.json` in this session only and are **never printed**."),
    ("KEYS - written to gemini_keys.json, never printed",
     "KEYS - written to keys.json, never printed"),
    ("""GEMINI_KEYS = [
    "PUT-GEMINI-KEY-1-HERE",
    "PUT-GEMINI-KEY-2-HERE",
]
Path("gemini_keys.json").write_text(json.dumps({"gemini_keys": GEMINI_KEYS}))
print(f"{len(GEMINI_KEYS)} key slot(s) written to gemini_keys.json (values never printed).")""",
     """GROQ_KEYS = [
    "PUT-GROQ-KEY-1-HERE",
    "PUT-GROQ-KEY-2-HERE",
]
Path("keys.json").write_text(json.dumps({"groq_keys": GROQ_KEYS}))
print(f"{len(GROQ_KEYS)} key slot(s) written to keys.json (values never printed).")"""),
    # ---- pip + transport note ----
    ("!pip install -q google-genai python-dotenv",
     "!pip install -q langchain-groq groq python-dotenv"),
    ("The pool speaks to Gemini through Google's official `google-genai` SDK. (Checked 2026-11-26: raw HTTPS calls with the key in a header are refused by Google for these keys — the SDK is the road that answers.)",
     "The pool speaks to Groq through LangChain's ChatGroq — the same road the earlier Groq lives (1-4 and the improved rounds) ran on, here and on Kaggle."),
    # ---- writefile list: no gemini_pool, no gemini runner ----
    ("""for _name in ("gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
              "gemini_pool.py", "agi_brick_groq.py", "improve.py", "improve2.py",
              "test_stub_run.py", "run_gemini_life.py"):""",
     """for _name in ("gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
              "agi_brick_groq.py", "improve.py", "improve2.py",
              "test_stub_run.py"):"""),
    # ---- setup markdown ----
    ("This builds the Gemini key pool, points every phase at the `gemini_life_data` folder, puts the board player in charge, loads the improvement files — and sets the phase caps in **calls**, Gemini's real budget (the improvement code was written for token budgets; here its meter reads the pool's own call counts from `usage_pool.json`).",
     "This builds the Groq key pool, points every phase at the `gemini_life_data` folder (the folder keeps the Gemini book's name — it is only a name), puts the board player in charge, and loads the improvement files with their original **token** caps — Groq's real budget."),
    # ---- setup code ----
    ("# ================= SETUP - the Gemini mind behind the doors =================",
     "# ================= SETUP - the Groq mind behind the doors ================="),
    ('os.environ["AGI_BRICK_MODEL"] = "gemini-3.5-flash-lite"  # the true label for the summary',
     'os.environ["AGI_BRICK_MODEL"] = "openai/gpt-oss-120b"  # the true label for the summary'),
    ('ab.MODEL = "gemini-3.5-flash-lite"  # set directly too: the board cell imports this module first',
     'ab.MODEL = "openai/gpt-oss-120b"  # set directly too: the board cell imports this module first'),
    ("from gemini_pool import GeminiPool", "from mind_pool import PoolMind"),
    ("pool = GeminiPool(OUT)", "pool = PoolMind(OUT)"),
    ("""# ---- the improvement caps, counted in CALLS (Gemini's binding budget) ----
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
print("Phase caps in calls: shell", imp2.SHELL_TOKEN_CAP // 1000, "| practice ladder", imp2.PRACTICE_TOKEN_CAP // 1000)""",
     """# ---- the improvement caps stay in TOKENS (Groq's binding budget) ----
# improve2's own meter sums tokens from the pool's usage file, and its
# caps were written for this pool: shell phase 500K tokens, ladder 600K.
# (The Gemini book re-counted them in calls; here nothing is re-counted.)
print("Improvement files loaded: learning set", imp.LEARN_LEVELS, "| ladder", imp2.LADDER_LEVELS,
      "| probe tries", imp2.MAX_PROBE_TRIES)
print("Phase caps in tokens: shell", imp2.SHELL_TOKEN_CAP, "| practice ladder", imp2.PRACTICE_TOKEN_CAP)"""),
    ('print("Life 4 fixes: a daily-wording 429 now rests a door for 90 seconds instead of closing it for the day (that trap cost Lives 2-3 whole phases); Arm E shuffles each entry\'s WHOLE content, not just its longest field; in-play marks are reported per arm.")',
     'print("Life 4 fixes: Arm E shuffles each entry\'s WHOLE content, not just its longest field; in-play marks are reported per arm. (The 429 door-rest fix lives in the Gemini pool; this Groq pool keeps its per-door token budget.)")'),
    # ---- export ----
    ("**Your keys are NEVER zipped** — `gemini_keys.json` is left out on purpose.",
     "**Your keys are NEVER zipped** — `keys.json` is left out on purpose."),
    ("""_code_files = ["gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
               "gemini_pool.py", "agi_brick_groq.py", "improve.py", "improve2.py",
               "run_gemini_life.py", "test_stub_run.py"]""",
     """_code_files = ["gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
               "agi_brick_groq.py", "improve.py", "improve2.py",
               "test_stub_run.py"]"""),
]

for old, new in REPLACEMENTS:
    n = src.count(old)
    if old.startswith("AGI_Brick_Life_GEMINI"):
        assert n >= 1, "notebook filename anchor missing"
        src = src.replace(old, new)
        continue
    assert n == 1, f"anchor found {n} times (need 1): {old[:70]!r}"
    src = src.replace(old, new, 1)

for gone in ("GeminiPool", "flash-lite", "google-genai",
             "run_gemini_life", "GEMINI_KEYS", "PUT-GEMINI", "_calls_total"):
    # note: "gemini_keys.json" may remain ONLY inside the export assert,
    # which forbids both key files from the zip on purpose.
    assert gone not in src, f"Gemini remnant left in the Groq builder: {gone}"

out = HERE / "build_groq_vnext2_notebook.py"
out.write_text(src)
print("written", out)
