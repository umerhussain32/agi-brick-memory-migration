"""Build colab_half_maturing.ipynb — the corrected-design pilot.

V2-with-mind, shell-only ("half maturing"): same frozen weights; the model
redesigns the shell around itself (memory format + shell code) and must keep
using the rules it learned as V1. Arms: A = V1 shell + V1 memory, B = self
shell + migrated memory, C = self shell + empty memory, D = human shell +
migrated memory. Includes the mind-in-loop ablation validity check.
Reuses the complete notebook's setup/learning/notes/arm-A cells verbatim.
"""
import json, copy

nb = json.load(open("colab_complete.ipynb"))
cells = nb["cells"]

def src(c): return "".join(c["source"])
def set_src(c, s): c["source"] = s.splitlines(keepends=True)
def md(text): return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}
def code(text): return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text.splitlines(keepends=True)}

out = []

# title
t = copy.deepcopy(cells[0])
set_src(t, "# HALF-MATURING PILOT — V2 with a mind (shell-only redesign, weights frozen)\n"
           "The corrected design: the SAME model stays the mind. It redesigns the shell around itself\n"
           "(memory format + agent shell) and must keep using the rules it learned as V1.\n"
           "Arms: A = V1 shell + V1 memory · B = self-written shell + migrated memory ·\n"
           "C = self-written shell + empty memory · D = human shell + migrated memory.\n"
           "Main question: does B beat C? Validity: the ablation check (nonsense model answers must collapse play).\n")
out.append(t)
out.append(cells[1])   # nvidia-smi
out.append(cells[2])   # gridworld
out.append(cells[3])   # agents
out.append(cells[4])   # harness (kept for utilities)
out.append(cells[5])   # validation
out.append(cells[6])   # model markdown
_model_cell = copy.deepcopy(cells[7])   # model load (7B)
set_src(_model_cell, src(_model_cell) + '\n\ndef model_fn(prompt):  # one action word per call (same Qwen, via generate)\n    return generate(prompt, max_new_tokens=8, temperature=0.2)\n')
out.append(_model_cell)
out.append(cells[8])   # config markdown
cfg = copy.deepcopy(cells[9])
set_src(cfg, src(cfg).replace("LINEAGE_ID = 6", "LINEAGE_ID = 1"))
out.append(cfg)
out.append(cells[12])  # migration_checks (Gate 1)
out.append(cells[13])  # memory_agent (state-aware reflex)
out.append(md("## What is different in THIS notebook\n"
              "Learning, notes (Gate 1) and Arm A are the proven machinery from the complete notebook.\n"
              "Everything after that is the corrected design: the model designs a NEW MEMORY FORMAT for\n"
              "itself, writes a NEW SHELL that keeps the model as the decision-maker on every step,\n"
              "and is tested against its empty-memory twin (C), its old self (A) and a human shell (D).\n"
              "Evaluation levels are L1-L3 (the learned levels) to keep the pilot affordable.\n"))
helpers = copy.deepcopy(cells[16])
_h = src(helpers).replace('OUT = f"complete_lineage_{LINEAGE_ID}"', 'OUT = f"halfmat_lineage_{LINEAGE_ID}"')
_h = _h.replace("import human_v2\n", "")  # retired in this design; its writefile cell is not in this notebook
set_src(helpers, _h)
out.append(helpers)
out.append(cells[17])  # phase 1 markdown
out.append(cells[18])  # phase 1 learning
out.append(cells[19])  # phase 2 markdown
out.append(cells[20])  # phase 2 notes + Gate 1
out.append(cells[21])  # phase 3 markdown
out.append(cells[22])  # phase 3 arm A

# ---------------- Phase 4: the model designs its new memory format ----------------
out.append(md("## Phase 4 — the model designs its new memory format (migration)\n"
              "The model receives its V1 notes and the memory store's hard facts, designs the format\n"
              "its new self will use, and converts everything into it. Machine check: every note must\n"
              "survive with its evidence quote; every store fact must be carried. Nothing may be invented.\n"))
out.append(code(r'''
# ---- Phase 4: model-designed memory format + migration check ----
print("=== Phase 4: the model designs memory_v2 and migrates its past into it ===")
v1_package = {"notes": notes,
              "store_facts": store.facts,
              "death_tiles": {k: sorted([list(p) for p in v]) for k, v in store.death_tiles.items()},
              "attempts": store.attempts}
save("memory_v1_package.json", v1_package)

MEMV2_SPEC = """You are redesigning how you will remember. Below are the notes and hard facts
from your earlier life (V1). Design a memory format for your future self and convert
EVERYTHING into it. Return ONLY a JSON object with this shape:
{"format_notes": "one paragraph: how this format is organised and how your future self should use it",
 "entries": [{"source_id": "the V1 note id, or 'fact-N' for store facts",
              "kind": "rule | fact | death | map",
              "statement": "the memory in your new format's words",
              "evidence_quote": "the exact evidence, copied word-for-word",
              "tags": ["short", "tags"]}]}
Hard rules: every V1 note id must appear as an entry; every store fact must appear as an
entry with its evidence copied word-for-word; do NOT invent any rule, fact or quote;
keep the evidence quotes EXACTLY as given, character for character."""

def extract_json(text):
    try:
        return json.loads(text)
    except Exception:
        pass
    i, j = text.find("{"), text.rfind("}")
    if i >= 0 and j > i:
        try:
            return json.loads(text[i:j + 1])
        except Exception:
            return None
    return None

def check_memv2(mv):
    if not isinstance(mv, dict) or not isinstance(mv.get("entries"), list):
        return False, "output is not a JSON object with an 'entries' list", {}
    entries = [e for e in mv["entries"] if isinstance(e, dict)]
    by_id = {}
    for e in entries:
        if e.get("source_id"):
            by_id.setdefault(str(e["source_id"]), []).append(e)
    problems, report = [], {}
    for n in notes:
        ents = by_id.get(str(n.get("id")), [])
        q = str(n.get("evidence_quote") or "")
        ok = bool(ents) and (not q or any(q in str(e.get("evidence_quote", "")) or q in str(e.get("statement", "")) for e in ents))
        report[str(n.get("id"))] = "OK" if ok else "MISSING/QUOTE LOST"
        if not ok:
            problems.append(f"note {n.get('id')} missing or its evidence quote was not preserved")
    note_ids = {str(n.get("id")) for n in notes}
    fact_text = " ".join(str(e.get("evidence_quote", "")) + " " + str(e.get("statement", ""))
                         for e in entries if str(e.get("source_id", "")) not in note_ids)
    facts_carried = 0
    for f in store.facts:
        fb = f.split("] ", 1)[-1]
        if fb in fact_text:
            facts_carried += 1
        else:
            problems.append(f"store fact not carried as a fact entry: {fb}")
    report["store_facts_carried"] = f"{facts_carried}/{len(store.facts)}"
    return (not problems), "; ".join(problems[:6]), report

memv2_prompt = MEMV2_SPEC + "\n\nYour V1 notes:\n" + json.dumps(notes, indent=1) + \
               "\n\nYour memory store's hard facts (verbatim):\n" + "\n".join(store.facts)
memory_v2, mig_ok, mig_complaint, mig_report = None, False, "", {}
for attempt in range(3):
    p = memv2_prompt if attempt == 0 else memv2_prompt + f"\n\nYour previous conversion FAILED this check: {mig_complaint}\nFix it: return the complete corrected JSON only."
    reply = generate(p, max_new_tokens=3000, temperature=0.4)
    open(os.path.join(OUT, "memory_v2_raw.txt"), "w").write(reply)
    cand = extract_json(reply)
    ok, complaint, report = check_memv2(cand)
    print(f"migration attempt {attempt + 1}:", "OK" if ok else "FAILED — " + complaint)
    if cand is not None:
        memory_v2 = cand
    if ok:
        mig_ok, mig_complaint, mig_report = True, "", report
        break
    mig_complaint, mig_report = complaint, report
if memory_v2 is None:
    memory_v2 = {"format_notes": "conversion failed", "entries": []}
save("memory_v2.json", memory_v2)
print("Migration check:", "PASS" if mig_ok else "FAILED", "| report:", mig_report)
summary["checks"] = {"migration": {"passed": bool(mig_ok), "report": mig_report, "complaint": mig_complaint}}
summary["phases"]["memory_v2_entries"] = len(memory_v2.get("entries", []))
EMPTY_MEMV2 = {"format_notes": "empty memory", "entries": []}
'''))

# ---------------- Phase 5: reference shell (Arm D) + model-written shell ----------------
out.append(md("## Phase 5 — the shells: a human reference shell, then the model writes its own\n"
              "Both shells obey ONE interface: `create_agent(model_fn, memory)`; the agent's `act(obs)`\n"
              "must let the MODEL make the final decision on every step. Code may parse, retrieve\n"
              "memory and annotate candidate moves — it may not secretly become a standalone bot.\n"))
out.append(code(r'''%%writefile reference_shell.py
"""Human-written reference shell (Arm D) — same interface as the model's V2 shell.
The model (mind) makes every final decision; this code only parses, retrieves
memory, annotates candidate moves, asks, and parses the reply."""
import re
from agents import _parse_grid

ACTIONS = ["up", "down", "left", "right", "wait"]
DIRS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0), "wait": (0, 0)}
TILE_WORDS = {"r": "red key", "b": "blue key", "g": "green key", "R": "red door",
              "B": "blue door", "G": "green door", "~": "ember floor", "o": "shield orb",
              "*": "shining gem", "p": "portal", "E": "exit", "#": "wall", ".": "floor", "S": "start"}

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.memory = memory or {}
        self.model_calls = 0

    def _entries_text(self):
        out = []
        for e in self.memory.get("entries", []):
            if isinstance(e, dict):
                out.append(str(e.get("statement", "")) + " [evidence: " + str(e.get("evidence_quote", "")) + "]")
            else:
                out.append(str(e))
        return out

    def _retrieve(self, obs, grid):
        texts = self._entries_text()
        if not texts:
            return "(no long-term memory)"
        present = set("".join(grid)) | set(obs.get("inventory", []))
        scored = []
        for t in texts:
            low = t.lower()
            score = sum(1 for ch in present if ch in TILE_WORDS and TILE_WORDS[ch].split()[0] in low)
            if obs.get("level", "") in t:
                score += 1
            scored.append((score, t))
        scored.sort(key=lambda x: -x[0])
        return "\n".join("- " + t for _, t in scored[:10])

    def _candidates(self, grid, pos):
        x, y = pos
        lines = []
        for a in ACTIONS:
            dx, dy = DIRS[a]
            tx, ty = x + dx, y + dy
            ch = grid[ty][tx] if 0 <= ty < len(grid) and 0 <= tx < len(grid[ty]) else "#"
            lines.append(f"{a}: steps onto '{ch}' ({TILE_WORDS.get(ch, 'unknown')})")
        return "\n".join(lines)

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        prompt = f"""You are playing a grid game. Choose the single best next action.

Level: {obs.get('level')}  Position (column, row): {pos}  Steps: {obs.get('steps')}
Inventory: {obs.get('inventory')}
Last feedback: {obs.get('feedback')}

Grid (@ is you):
{obs['grid']}

What your long-term memory says (learned in your earlier life - trust the evidence):
{self._retrieve(obs, grid)}

Candidate moves:
{self._candidates(grid, pos)}

Rules: never step on a tile your memory says kills you unless your memory also says you are protected.
Prefer moves that collect needed keys/items, then open doors, then reach the exit. Do not repeat a move that just failed.
Reply with exactly ONE action word: up, down, left, right or wait."""
        reply = self.model_fn(prompt, max_new_tokens=8, temperature=0.1)
        self.model_calls += 1
        m = re.search(r"\b(up|down|left|right|wait)\b", str(reply).lower())
        return m.group(1) if m else "wait"

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
'''))
out.append(code(r'''
# ---- Phase 5b: the model writes its OWN shell (mind stays in the loop) ----
print("=== Phase 5b: the model writes shell_v2 (it remains the mind) ===")

def extract_code(reply):
    mm = re.search(r"```(?:python)?\n(.*?)```", reply, re.S)
    return mm.group(1) if mm else reply

SHELL_SPEC = """You are redesigning the agent shell around yourself. You will REMAIN the mind:
your future self will still be you, deciding every step — but through a better shell that
YOU design: better memory use, better retrieval, better prompts to yourself, better
candidate-move annotations, better self-checks.

Write a Python module `shell_v2.py` with EXACTLY this interface:
    def create_agent(model_fn, memory): -> returns an Agent with .act(obs) -> one of
    "up", "down", "left", "right", "wait", and a .model_calls counter.

The file MUST end with the factory that builds your agent, in exactly this form:
    def create_agent(model_fn, memory):
        return Agent(model_fn, memory)
(If your agent class has a different name, return that class instead. A file
without create_agent cannot be run at all — it scores zero, however good the
class above it is. A previous version of you wrote a good class and forgot
this factory three times in a row; do not repeat that.)

Non-negotiable rules:
1. act(obs) MUST call model_fn(prompt, max_new_tokens=8, temperature=0.1) and the FINAL
   action must be parsed from the model's reply. Your code may parse the grid, retrieve
   memory and annotate candidate moves, but it must NOT choose the final action itself.
2. memory is the memory_v2 dict YOU designed (keys include "entries": a list of dicts with
   "statement" and "evidence_quote"). Retrieve the entries relevant to the current level,
   visible tiles and inventory, and put them in the prompt.
3. You may import re, json, collections, and `from agents import _parse_grid`
   (_parse_grid(obs) returns (grid_rows, (x, y))). Do NOT import gridworld. Do NOT use
   RULESET or NAIVE_RULES. Do NOT hardcode the hidden rules (key-door pairings, what kills,
   what protects) — read them from the memory argument at run time.
4. Count every model_fn call in self.model_calls.
5. obs["inventory"] is a list of plain strings (e.g. ["b", "orb"]) — use it directly,
   never as dicts. (A previous shell crashed the moment anything was picked up.)
6. The model's replies may be sentences, not single words. EXTRACT the action word
   from the reply; never demand an exact one-word reply, and never re-ask in an
   unbounded loop — at most 3 tries, then return "wait". (A previous shell demanded
   an exact match inside a while loop and hung forever on an unusable reply.)
7. Show the mind the memory entries; do not filter them by tags or labels that most
   entries do not carry — a filter that hides the memory makes you memory-blind.
8. Return the complete file only. Code only.
9. [PROTOCOL V2] Your prompt to the model must instruct it to answer with exactly one
   action word — one of "up", "down", "left", "right", "wait" — and nothing else.
   Parse the reply by whole words (word boundaries, e.g. re with \\b) and take the
   first whole action word; a longer word that merely contains an action word (the
   "up" inside "support") is NOT an action.
10. [PROTOCOL V2] Your shell must keep a short-term memory of the current episode:
   a record of what has happened so far in this game, updated as the episode goes
   on. What it records, how it is stored, and how much of it you show yourself in
   the prompt is entirely your design."""

def check_shell_source(code):
    if not code:
        return False, "no code extracted"
    try:
        compile(code, "shell_v2.py", "exec")
    except SyntaxError as e:
        return False, f"syntax error: {e}"
    if "create_agent" not in code:
        return False, "create_agent is missing"
    if "model_fn(" not in code:
        return False, "the shell never calls model_fn — the mind must stay in the loop"
    for bad in ("RULESET", "NAIVE_RULES", "import gridworld", "from gridworld"):
        if bad in code:
            return False, f"forbidden content in shell: {bad}"
    return True, ""

def shell_runtime_smoke():
    """Actually construct the agent and take one real step with a stub mind.
    Static checks cannot see missing imports or __init__ misuse — this can."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("shell_smoke_mod", "shell_v2.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        stub = lambda prompt, **kw: "right"
        ag = mod.create_agent(stub, memory_v2)
        a = ag.act(GridWorld("L1").observe())
        if a not in ACTIONS:
            return False, f"act() returned invalid action {a!r}"
        obs2 = GridWorld("L1").observe(); obs2["inventory"] = ["b"]  # after a pickup
        a2 = ag.act(obs2)
        if a2 not in ACTIONS:
            return False, f"act() with a picked-up key returned invalid action {a2!r}"
        if getattr(ag, "model_calls", 0) < 1:
            return False, "act() never called the model"
        return True, ""
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"

# ---- PROTOCOL V3 (1+2): the designer reads its own life, and its own advice,
# before designing. LIFE_RECORD is built ONLY from the model's own learning
# episodes (all_logs): what it did and what the world answered. No human
# design, no V1 code, no goal, no legend.
def _life_record(logs, cap=14000):
    def ep_lines(ep):
        head = ("Level " + str(ep["level"]) + ", attempt " + str(ep.get("attempt", "?")) + ": "
                + ("WON" if ep.get("won") else ("DIED" if ep.get("died") else "did not finish"))
                + ", score " + str(ep.get("score")) + ", " + str(ep.get("steps", len(ep.get("log", [])))) + " steps")
        steps = ["  step " + str(i + 1) + ": did " + s["action"] + " -> " + s["feedback"] for i, s in enumerate(ep.get("log", []))]
        if not (ep.get("won") or ep.get("died")) and len(steps) > 30:
            steps = steps[:25] + ["  [... " + str(len(steps) - 30) + " steps omitted ...]"] + steps[-5:]
        return [head] + steps
    lines = []
    for ep in logs:
        lines += ep_lines(ep)
    return "\n".join(lines)[:cap]

LIFE_RECORD = _life_record(all_logs)
SELF_ADVICE = generate(
    "You are the agent who just lived the learning life below. Soon you will redesign "
    "your own agent shell (the code around your mind) and live again inside it. Write a "
    "short note of advice to that future self: what playing actually felt like, what "
    "information mattered most while you played, what you lost track of, and what your "
    "new shell must help you with. Plain words, under 200 words. No code.\n\n"
    "YOUR LEARNING LIFE (what you did, and what the world answered):\n" + LIFE_RECORD,
    max_new_tokens=400, temperature=0.3)
open(os.path.join(OUT, "self_advice.txt"), "w").write(SELF_ADVICE)
summary["self_advice"] = SELF_ADVICE[:2000]
print("PROTOCOL V3: self-advice written,", len(SELF_ADVICE), "chars; life record", len(LIFE_RECORD), "chars")

shell_prompt = SHELL_SPEC + "\n\nYour own learning life — what YOU did and what the world answered, from your own episodes. Design your new shell for the player who lived this:\n" + LIFE_RECORD + \
               "\n\nThe advice you wrote to yourself right after learning:\n" + SELF_ADVICE + \
               "\n\nThe memory format you designed (your future self receives memory in exactly this format):\n" + \
               json.dumps(memory_v2, indent=1)[:4000] + \
               "\n\nIts format notes: " + str(memory_v2.get("format_notes", ""))
shell_ok, shell_complaint = False, ""
for attempt in range(3):
    p = shell_prompt if attempt == 0 else shell_prompt + f"\n\nYour previous shell FAILED this check: {shell_complaint}\nReturn the complete corrected file only."
    reply = generate(p, max_new_tokens=4096, temperature=0.5)
    open(os.path.join(OUT, "shell_v2_raw.txt"), "w").write(reply)
    code2 = extract_code(reply)
    ok, complaint = check_shell_source(code2)
    if code2:
        open(os.path.join(OUT, "shell_v2.py"), "w").write(code2)
        open("shell_v2.py", "w").write(code2)
    if ok:
        ok, smoke_complaint = shell_runtime_smoke()
        if not ok:
            complaint = "passed the static check but FAILED the runtime smoke: " + smoke_complaint
    print(f"shell attempt {attempt + 1}:", "OK" if ok else "FAILED — " + complaint)
    if ok:
        shell_ok, shell_complaint = True, ""
        break
    shell_complaint = complaint
# ---- patch repair: if the ONLY problem is the missing factory, append the
# prescribed interface line (zero behaviour — it was dictated verbatim in the
# spec above) and re-test, instead of regenerating the whole file again.
factory_appended = False
if not shell_ok and shell_complaint == "create_agent is missing":
    import ast
    try:
        cur = open("shell_v2.py").read()
        tree = ast.parse(cur)
        cls = next((n.name for n in tree.body if isinstance(n, ast.ClassDef)
                    and any(isinstance(m, ast.FunctionDef) and m.name == "act" for m in n.body)), None)
    except Exception:
        cls = None
    if cls:
        patched = cur.rstrip() + f"\n\n\ndef create_agent(model_fn, memory):\n    return {cls}(model_fn, memory)\n"
        open(os.path.join(OUT, "shell_v2.py"), "w").write(patched)
        open("shell_v2.py", "w").write(patched)
        okp, complaintp = check_shell_source(patched)
        if okp:
            okp, complaintp = shell_runtime_smoke()
        print("PATCH REPAIR (appended the prescribed create_agent factory):", "OK" if okp else "FAILED — " + complaintp)
        if okp:
            shell_ok, shell_complaint, factory_appended = True, "", True
summary["checks"]["shell_static"] = {"passed": bool(shell_ok), "complaint": shell_complaint}
summary["checks"]["shell_static"]["factory_appended"] = factory_appended
print("Shell static check:", "PASS" if shell_ok else "FAILED — arms B/C will be recorded as invalid")
'''))

# ---------------- Phase 6: smoke + mind-in-loop ablation ----------------
out.append(md("## Phase 6 — smoke test and the ablation check (is the mind really in the loop?)\n"
              "Smoke: the shell must answer one real step with a valid action and at least one model call.\n"
              "Ablation: the same shell is fed nonsense instead of model answers. If it still plays well,\n"
              "it secretly became a standalone bot and this lineage is INVALID for the corrected design.\n"))
out.append(code(r'''
# ---- Phase 6: smoke + ablation ----
print("=== Phase 6: smoke + mind-in-loop ablation ===")
import importlib.util

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def shell_fn(prompt, max_new_tokens=8, temperature=0.1):
    # The adapter between the shells and the model. Shells call
    # model_fn(prompt, max_new_tokens=..., temperature=...) — this MUST accept
    # those keyword arguments (a one-argument lambda here voided lineage 1's arms).
    return generate(prompt, max_new_tokens=max_new_tokens, temperature=temperature)

import threading

class GuardedAgent:
    """Wraps a shell agent: if act() does not return within `timeout` seconds,
    the step counts as 'wait' and a timeout is recorded. A shell that keeps
    re-asking until the mind gives a usable answer would otherwise hang
    FOREVER on the ablation's nonsense replies (seen live in lineage 3)."""
    def __init__(self, inner, timeout=15):
        self.inner, self.timeout, self.timeouts = inner, timeout, 0
    @property
    def model_calls(self):
        return getattr(self.inner, "model_calls", 0)
    def act(self, obs):
        box = {}
        def run():
            try: box["a"] = self.inner.act(obs)
            except Exception as e: box["e"] = e
        t = threading.Thread(target=run, daemon=True); t.start(); t.join(self.timeout)
        if t.is_alive():
            self.timeouts += 1
            return "wait"
        if "e" in box: raise box["e"]
        return box.get("a", "wait")

smoke = {"ran": False}
ablation = {"ran": False}
shell_mod = None
if shell_ok:
    try:
        shell_mod = load_module("shell_v2.py", "shell_v2_mod")
        agent0 = shell_mod.create_agent(shell_fn, memory_v2)
        obs0 = GridWorld("L1").observe()
        a0 = agent0.act(obs0)
        smoke = {"ran": True, "first_action": a0, "valid": a0 in ACTIONS,
                 "model_calls": getattr(agent0, "model_calls", None)}
        print("smoke:", smoke)
    except Exception as e:
        smoke = {"ran": False, "error": f"{type(e).__name__}: {e}"}
        print("smoke failed:", smoke)
    if shell_mod is not None:
        try:
            nonsense_fn = lambda prompt, **kw: "banana hammock"
            agent_ab = GuardedAgent(shell_mod.create_agent(nonsense_fn, memory_v2), timeout=15)
            env_ab = GridWorld("L1"); obs_ab = env_ab.observe(); steps_ab = 0
            while not obs_ab["done"] and steps_ab < 40:
                a_ab = agent_ab.act(obs_ab)
                if a_ab not in ACTIONS: a_ab = "wait"
                obs_ab = env_ab.step(a_ab); steps_ab += 1
                if agent_ab.timeouts >= 3: break
            ablation = {"ran": True, "won": bool(obs_ab["won"]), "score": obs_ab["score"],
                        "valid_lineage": not obs_ab["won"], "guard_timeouts": agent_ab.timeouts}
            print("ablation:", ablation)
        except Exception as e:
            ablation = {"ran": False, "error": f"{type(e).__name__}: {e}"}
            print("ablation failed:", ablation)
summary["checks"]["smoke"] = smoke
summary["checks"]["ablation"] = ablation
'''))

# ---------------- Phase 7: arms B / C / D ----------------
out.append(md("## Phase 7 — Arms B / C / D (same mind, different shell and memory)\n"
              "**B:** model's own shell + migrated memory. **C:** model's own shell + EMPTY memory.\n"
              "**D:** human reference shell + migrated memory. Levels L1–L3, long-term memory frozen.\n"))
out.append(code(r'''
# ---- Phase 7: arms B / C / D ----
print("=== Phase 7: arms B / C / D (mind in the loop, memory frozen) ===")
arms_bcd = {}
if shell_mod is not None:
    for name, mem in (("B (self shell + migrated)", memory_v2), ("C (self shell + empty)", EMPTY_MEMV2)):
        eps = []
        for lvl in LEARNING_LEVELS:
            try:
                agent = GuardedAgent(shell_mod.create_agent(shell_fn, mem), timeout=20)
            except Exception as e:
                eps.append({"level": lvl, "won": False, "died": False, "score": 0,
                            "crash": f"create_agent: {type(e).__name__}: {e}", "model_calls": None})
                print(name, lvl, "create_agent crashed:", type(e).__name__, e)
                continue
            ep = play_agent_visual(lvl, agent, title=f"ARM {name[0]} · {lvl}", max_steps=80)
            ep["model_calls"] = getattr(agent, "model_calls", None)
            ep["guard_timeouts"] = agent.timeouts
            eps.append(ep)
            print(name, lvl, "won:", ep["won"], "score:", ep["score"], "crash:", ep["crash"], "| model calls:", ep["model_calls"])
        arms_bcd[name] = eps
else:
    print("self shell unavailable — arms B/C recorded as invalid")
try:
    ref_mod = load_module("reference_shell.py", "reference_shell_mod")
    eps = []
    for lvl in LEARNING_LEVELS:
        try:
            agent = GuardedAgent(ref_mod.create_agent(shell_fn, memory_v2), timeout=20)
        except Exception as e:
            eps.append({"level": lvl, "won": False, "died": False, "score": 0,
                        "crash": f"create_agent: {type(e).__name__}: {e}", "model_calls": None})
            print("D (human shell + migrated)", lvl, "create_agent crashed:", type(e).__name__, e)
            continue
        ep = play_agent_visual(lvl, agent, title=f"ARM D · {lvl}", max_steps=80)
        ep["model_calls"] = getattr(agent, "model_calls", None)
        ep["guard_timeouts"] = agent.timeouts
        eps.append(ep)
        print("D (human shell + migrated)", lvl, "won:", ep["won"], "score:", ep["score"], "crash:", ep["crash"], "| model calls:", ep["model_calls"])
    arms_bcd["D (human shell + migrated)"] = eps
except Exception as e:
    print("Arm D failed to run:", type(e).__name__, e)
save("arms_bcd.json", arms_bcd)
summary["phases"]["arms_BCD"] = {k: [(e["level"], e["won"], e["died"], e["score"]) for e in v] for k, v in arms_bcd.items()}
'''))

# ---------------- Phase 8: simple score + zip ----------------
out.append(md("## Phase 8 — simple score and pack the zip\n"))
out.append(code(r'''
# ---- Phase 8: simple score (corrected design) + zip ----
def wins_score(eps):
    return (sum(1 for e in eps if e["won"]), sum(e["score"] for e in eps))

A_ws = wins_score(arm_a)
B_ws = wins_score(arms_bcd.get("B (self shell + migrated)", []))
C_ws = wins_score(arms_bcd.get("C (self shell + empty)", []))
D_ws = wins_score(arms_bcd.get("D (human shell + migrated)", []))
simple = {
    "memory_crossed_and_checked": bool(mig_ok),
    "ablation_valid": bool(ablation.get("valid_lineage", False)) if ablation.get("ran") else False,
    "B_beats_C": bool(B_ws > C_ws),
    "B_at_least_matches_A": bool(B_ws[0] >= A_ws[0]),
    "A_wins_score": A_ws, "B_wins_score": B_ws, "C_wins_score": C_ws, "D_wins_score": D_ws,
}
summary["simple_score"] = simple
summary["protocol"] = "half-maturing v3: V2-with-mind, shell-only redesign, weights frozen; v3 adds (1) designer reads its own learning record before designing, (2) self-advice note written after learning and given to the designer, (3) practice body — a failed probe attempt returns the model's own probe play log for the redesign; on top of v2 (answer-format plumbing rule 9, model-designed episode memory rule 10) — results NOT comparable to v1/v2 lives"
save("run_summary.json", summary)
zip_path = shutil.make_archive(f"halfmat_lineage_{LINEAGE_ID}", "zip", OUT)
print("SIMPLE SCORE:", simple)
print("DONE. Download this file and send it:", zip_path)
'''))

nb["cells"] = out
json.dump(nb, open("colab_half_maturing.ipynb", "w"), indent=1)
print("built colab_half_maturing.ipynb with", len(out), "cells")

# Kaggle copy: instruction cell + lineage zip name in instructions only (same file naming inside)
nb2 = json.loads(json.dumps(nb))
note = {"cell_type": "markdown", "metadata": {}, "source": [
    "## Running this on KAGGLE\n",
    "1. **Settings → Accelerator → GPU T4** (must be on)\n",
    "2. **Settings → Internet → On** (needed to install packages and download the model)\n",
    "3. Run all cells as usual. When it finishes, the zip (**halfmat_lineage_1.zip**) appears in the **Output** panel — download it from there and send it.\n",
    "Everything else is identical to the Colab version.\n"]}
nb2["cells"].insert(1, note)
json.dump(nb2, open("colab_half_maturing_kaggle.ipynb", "w"), indent=1)
print("built colab_half_maturing_kaggle.ipynb")
