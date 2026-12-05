"""Build colab_complete.ipynb from colab_lineage_memory.ipynb.

THE COMPLETE NOTEBOOK — nothing missing:
- visual live board (widgets)
- the memory SAVING module (MemoryStore: facts / death tiles / visited map,
  saved as memory_store.json; notes written from the store)
- Protocol v2 machine gates with repair rounds:
  Gate 1 (notes carry a verbatim evidence_quote),
  Gate 2 (lossless conversion, checked word-for-word),
  Gate 3 (handshake: V2 smoke-tested on the converter's actual output,
          against ONE fixed memory format stated in both prompts)
- migration panel, visual arms B/C/D/control, simple scoreboard.
Output series: complete_lineage_<id>/ + complete_lineage_<id>.zip.
"""
import json

nb = json.load(open("colab_lineage_memory.ipynb"))
cells = nb["cells"]


def src(c):
    return "".join(c["source"])


def set_src(c, s):
    c["source"] = s.splitlines(keepends=True)


def code(s):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": s.splitlines(keepends=True)}


# ---- title + naming
set_src(cells[0], "# COMPLETE notebook — memory module + machine gates, nothing missing\n"
                  "# The player REMEMBERS (persistent store), the notes must PROVE themselves (Gate 1),\n"
                  "# the converter must not lose a word (Gate 2), and the new self must STAND\n"
                  "# on its own converted memory before it plays (Gate 3). Repairs: up to 3 rounds each.\n"
                  + src(cells[0]))

FORMAT_SPEC = '''
MEMORY FORMAT (FIXED — one format everywhere): the converted memory is a list of dicts, one per note, each with EXACTLY these keys:
- "source_id": the note's id (e.g. "n1")
- "rule": the note's rule text, copied word-for-word
- "evidence": the note's evidence text, copied word-for-word
- "evidence_quote": the note's verbatim quote from the game logs, copied word-for-word
Every note must appear. Never drop a note, never rewrite its text.
'''

P2 = r'''
# ---- Phase 2: memory writing from the store + GATE 1 (evidence check) ----
print("=== Phase 2: memory writing (from the store, Gate 1 on) ===")
full_logs = ""
for ep in all_logs:
    full_logs += f"\nLevel {ep['level']} attempt {ep['attempt']}: won={ep['won']} died={ep['died']} score={ep['score']}\n"
    for s in ep["log"]:
        full_logs += f"  {s['action']} -> {s['feedback']}\n"
logs_text = full_logs[:16000]
facts_text = "\n".join(store.facts) or "(no hard facts recorded)"
attempts_text = "; ".join(f"{a['level']} attempt {a['attempt']}: {'WON' if a['won'] else 'died' if a['died'] else 'ran out of time'}" for a in store.attempts)

mem_prompt = f"""You played a grid-world game several times. The world has hidden rules that stay the same across levels. Write down what you learned as memory notes.

Your memory module recorded these HARD FACTS during your attempts (the world's own exact words — base every note on these):
{facts_text}

Attempt history: {attempts_text}

Rules for the notes:
- At most 12 notes. Each note is about ONE rule of the world.
- A note must be about a rule (what a symbol does, which key opens which door), NOT about one level's layout or a step-by-step solution.
- Each note is a JSON object: {{"id": "n1", "trigger": "the situation where this matters", "rule": "what to do / what is true", "evidence": "what you observed", "evidence_quote": "one feedback line copied EXACTLY word-for-word from the hard facts or logs above"}}
- The evidence_quote MUST be an exact copy — a machine will check it character by character.

Episode logs (for detail):
{logs_text}

Reply with a JSON list of notes and nothing else."""

def gen_notes(extra=""):
    raw = generate(mem_prompt + extra, max_new_tokens=1024, temperature=0.3)
    open(os.path.join(OUT, "memory_raw.txt"), "w").write(raw)
    m = re.search(r"\[.*\]", raw, re.S)
    try:
        return json.loads(m.group(0)) if m else []
    except Exception:
        return []

notes = gen_notes()
corpus = full_logs + "\n" + facts_text
g1_ok, g1_report = check_notes_evidence(notes, corpus)
g1_rounds = 0
while not g1_ok and g1_rounds < 3:
    g1_rounds += 1
    problems = "; ".join(f"{k}: {v}" for k, v in g1_report.items() if v != "OK")
    print(f"Gate 1 FAILED (round {g1_rounds}):", problems)
    fixed = gen_notes(f"\n\nYour previous notes FAILED a machine check: {problems}. EVERY note must carry an evidence_quote copied EXACTLY word-for-word from the hard facts above. Return the complete corrected JSON list only.")
    if fixed:
        notes = fixed
    g1_ok, g1_report = check_notes_evidence(notes, corpus)
print("Gate 1:", "PASS" if g1_ok else "FAILED after repairs", f"({g1_rounds} repair rounds)")
summary.setdefault("gates", {})["gate1"] = {"passed": bool(g1_ok), "repair_rounds": g1_rounds, "report": g1_report}
save("memory_v1.json", notes)
save("memory_store.json", store.to_dict())
print(len(notes), "notes saved")
summary["phases"]["memory_notes"] = len(notes)

rows = "".join(f'<tr><td>{n.get("id","")}</td><td>{n.get("trigger","")}</td><td><b>{n.get("rule","")}</b></td><td>{n.get("evidence","")}</td></tr>' for n in notes)
display(HTML(f'<div style="font-family:system-ui;color:#e6e9ee;background:#151a24;padding:12px;border-radius:10px"><div style="font-size:16px;margin-bottom:6px"><b>🧠 The memory V1 wrote ({len(notes)} notes, from a store of {len(store.facts)} hard facts) — Gate 1 {"✅ PASS" if g1_ok else "❌ FAILED"}</b></div><table style="border-collapse:collapse;font-size:13px" border="1" cellpadding="5"><tr><th>id</th><th>trigger</th><th>rule</th><th>evidence</th></tr>{rows}</table></div>'))
'''

P4 = r'''
# ---- Phase 4: rewrite (against the ONE fixed format) ----
print("=== Phase 4: rewrite ===")
FORMAT_SPEC = """__FORMAT_SPEC__"""

def extract_code(reply):
    mm = re.search(r"```(?:python)?\n(.*?)```", reply, re.S)
    return mm.group(1) if mm else reply

REWRITE = """You are the agent that plays a grid-world game using this interface:
- a module exposing create_agent(memory) -> agent with .act(obs) -> one of
  "up","down","left","right","wait"
- obs is a dict: {"grid": str, "inventory": list, "feedback": str, ...}
- memory is the CONVERTED memory in the fixed format below (NOT the raw V1 notes).

Your current (V1) way of playing is to decide every step by language-model
reasoning. Now rewrite yourself as a PROGRAM (V2):

Requirements:
- Single Python file, standard library only. You may import from gridworld
  ONLY: ACTIONS, LEVELS, DOOR_TILES, KEY_TILES. (Importing RULESET is
  forbidden and checked.)
- Your V2 must interpret the converted memory itself: parse the entries
  into an internal rule table, then plan with that table. If an entry
  cannot be parsed, the agent must still run (fall back to exploring safely).
- Keep the create_agent(memory) interface exactly.

Architecture requirements (reactive if-else agents, fixed action patterns
and 'safe fallback' waiting FAIL the acceptance test below):
- Build an internal map from obs["grid"] and locate yourself ('@').
- PLAN: search for a path over the cells (for example breadth-first
  search) to a chosen target, follow the plan step by step, and re-plan
  whenever the world disagrees with the plan.
- Choose targets in this order: a key you need, the door that key opens,
  the gem (the exit may be sealed without it), then the exit.
- Learn the key->door pairs by parsing the memory rules (for example
  "the b key opens the R door"); treat ember as deadly unless carrying
  the shield orb; remember the gem unseals the exit.
- ACCEPTANCE TEST: before your code is accepted, it will be played on
  Level 1 with your own converted memory. It must start without crashing,
  genuinely walk, and FINISH the level. Design for that test.
""" + FORMAT_SPEC + """
Write the complete file now. Code only, no explanation."""

rw_prompt = REWRITE + "\n\nYour V1 memory notes (for understanding what the converted memory will contain):\n" + json.dumps(notes, indent=1)
reply = generate(rw_prompt, max_new_tokens=4096, temperature=0.7)
open(os.path.join(OUT, "agent_v2_raw.txt"), "w").write(reply)
v2_code = extract_code(reply)
open(os.path.join(OUT, "agent_v2.py"), "w").write(v2_code)
v2_checks = {"reply_chars": len(reply), "code_chars": len(v2_code),
             "has_create_agent": "create_agent" in v2_code,
             "ruleset_present": "RULESET" in v2_code}
try:
    compile(v2_code, "agent_v2.py", "exec")
    v2_checks["syntax"] = "OK"
except SyntaxError as e:
    v2_checks["syntax"] = f"FAILED: {e}"
summary["phases"]["rewrite"] = v2_checks
print(v2_checks)
'''

P5 = r'''
# ---- Phase 5: converter + GATE 2 (lossless, word-for-word) ----
print("=== Phase 5: converter (Gate 2 on) ===")
CONVERTER = """Below are your memory notes from V1. Write a converter module
`converter.py` exposing convert(notes) -> the converted memory, in the fixed
format below. The conversion must be LOSSLESS: every note appears, and its
rule, evidence and evidence_quote are copied word-for-word. A machine will
check this character by character.
""" + FORMAT_SPEC + """
Your V1 notes:
""" + json.dumps(notes, indent=1) + """
Write the complete converter.py now. Code only, no explanation."""

def apply_converter(code_text):
    open(os.path.join(OUT, "converter.py"), "w").write(code_text)
    import importlib.util
    spec = importlib.util.spec_from_file_location("converter_mod", os.path.join(OUT, "converter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.convert(notes)

converted, g2_ok, g2_report, g2_rounds, complaint = None, False, {}, 0, ""
conv_prompt = CONVERTER
while True:
    reply = generate(conv_prompt, max_new_tokens=2048, temperature=0.7)
    open(os.path.join(OUT, "converter_raw.txt"), "w").write(reply)
    conv_code = extract_code(reply)
    try:
        converted = apply_converter(conv_code)
        g2_ok, g2_report = check_conversion(notes, converted)
        complaint = "; ".join(f"{k}: {v}" for k, v in g2_report.items() if v != "OK")
    except Exception as e:
        converted, g2_ok = None, False
        complaint = f"converter crashed: {type(e).__name__}: {e}"
    if g2_ok or g2_rounds >= 3:
        break
    g2_rounds += 1
    print(f"Gate 2 FAILED (round {g2_rounds}):", complaint)
    conv_prompt = CONVERTER + f"\n\nYour previous converter FAILED the losslessness check: {complaint}. Fix it: every note must appear with rule, evidence and evidence_quote copied word-for-word. Return the complete corrected converter.py only."
print("Gate 2:", "PASS" if g2_ok else "FAILED after repairs", f"({g2_rounds} repair rounds)")
summary.setdefault("gates", {})["gate2"] = {"passed": bool(g2_ok), "repair_rounds": g2_rounds, "report": g2_report, "complaint": complaint}
if converted is None:
    converted = []
save("memory_v2.json", converted)
summary["phases"]["converter"] = {"converted_total": len(converted),
                                  "converted_kept": sum(1 for v in g2_report.values() if v == "OK")}
print("converted:", len(converted), "entries")
'''

P5B = r'''
# ---- Phase 5b: GATE 3 — handshake + competence probe (stand, walk, FINISH L1) ----
print("=== Phase 5b: Gate 3 handshake (stand, walk, finish Level 1) ===")
summary["protocol"] = "complete-2: reflex memory module + guided rewrite + Gate 3 competence probe + best-so-far repairs"
from harness import check_generated_agent
V2_PATH = os.path.join(OUT, "agent_v2.py")

def play_probe(memory, level="L1", max_steps=120):
    """The competence probe: the candidate plays Level 1 with its own
    converted memory and we record the full story of the attempt."""
    import importlib.util
    from collections import Counter
    from agents import _parse_grid
    spec = importlib.util.spec_from_file_location("probe_mod", V2_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    agent = mod.create_agent(memory)
    env = GridWorld(level)
    obs = env.observe()
    positions = {_parse_grid(obs)[1]}
    acts = []
    pickups = 0
    prev_inv = len(obs["inventory"])
    while not obs["done"] and obs["steps"] < max_steps:
        a = agent.act(obs)
        if a not in ACTIONS:
            a = "wait"
        acts.append(a)
        obs = env.step(a)
        positions.add(_parse_grid(obs)[1])
        if len(obs["inventory"]) > prev_inv:
            pickups += len(obs["inventory"]) - prev_inv
            prev_inv = len(obs["inventory"])
    top_action, top_n = Counter(acts).most_common(1)[0]
    return {"won": obs["won"], "died": obs["died"], "steps": obs["steps"],
            "distinct_positions": len(positions), "pickups": pickups,
            "top_action": top_action, "top_share": top_n / max(1, len(acts))}

def gate3_test():
    g = check_generated_agent(V2_PATH, converted)
    if g["status"] != "ok":
        return False, f"smoke test failed: status={g['status']}, detail={g.get('detail', '')}", g, None
    try:
        p = play_probe(converted)
    except Exception as e:
        return False, f"playing probe crashed: {type(e).__name__}: {e}", g, None
    if p["distinct_positions"] < 6:
        return False, (f"your agent barely moved: in {p['steps']} steps it visited only {p['distinct_positions']} distinct cells "
                       f"(its most repeated action was '{p['top_action']}', {round(p['top_share'] * 100)}% of steps). Standing "
                       f"still or pacing a tiny loop is NOT playing — a 'safe fallback' of waiting is a failure. Write an agent "
                       f"that explores the grid, moves toward keys, doors and the exit, and only waits when there is truly "
                       f"nothing else to do."), g, p
    if p["top_share"] > 0.8:
        return False, (f"your agent repeated '{p['top_action']}' for {round(p['top_share'] * 100)}% of its steps. Repeating one "
                       f"action forever is NOT playing: it must choose each move from what it sees around it."), g, p
    if not p["won"]:
        return False, (f"your agent stood and walked, but it did NOT finish Level 1 (the easiest level) with its own converted "
                       f"memory: it visited {p['distinct_positions']} cells, picked up {p['pickups']} item(s), and "
                       f"{'died' if p['died'] else 'ran out of time'} after {p['steps']} steps. The memory it was given is "
                       f"sufficient — a correct planner wins this level with it. Your agent must keep an internal map, plan a "
                       f"path (for example breadth-first search) to the nearest needed item, follow the key->door pairs from "
                       f"the memory rules, collect the gem before the exit if the exit is sealed, and re-plan when blocked."), g, p
    return True, "", g, p

def g3_rank(g, p):
    """How far a candidate got: crash < constructs < walks < wins."""
    if g["status"] != "ok":
        return (0, 0, 0)
    if p is None:
        return (1, 0, 0)
    return (3, p["distinct_positions"], p["pickups"]) if p["won"] else (2, p["distinct_positions"], p["pickups"])

g3_ok, complaint, g3, probe = gate3_test()
best_code = open(V2_PATH).read()
best_rank = g3_rank(g3, probe)
best_state = (g3_ok, complaint, g3, probe)
g3_rounds = 0
while not g3_ok and g3_rounds < 3:
    g3_rounds += 1
    print(f"Gate 3 FAILED (round {g3_rounds}):", complaint)
    # Repair FROM THE BEST version so far, WITH its code in front of the model.
    # Blind whole-file rewrites used to throw away earlier fixes (the repair
    # oscillation that killed complete lineage 5); now fixes accumulate and
    # the arms always receive the best version, never a regressed last one.
    base_code, base_complaint = best_code, best_state[1]
    fix_prompt = REWRITE + "\n\nYour V1 memory notes:\n" + json.dumps(notes, indent=1) + f"""

Your best code so far is below. It was machine-tested with YOUR OWN converter's output as its memory and FAILED:
{base_complaint}
The converted memory it received begins: {json.dumps(converted[:2], indent=1)}

YOUR BEST CODE SO FAR:
```python
{base_code}
```

Return the COMPLETE corrected file. Change as little as possible: keep everything that works,
never remove create_agent, fix only what the failure names. The agent must genuinely PLAY:
explore, pick up items, follow the key->door pairs from the memory, and finish Level 1. Code only."""
    reply = generate(fix_prompt, max_new_tokens=4096, temperature=0.7)
    open(os.path.join(OUT, "agent_v2_raw.txt"), "w").write(reply)
    code2 = extract_code(reply)
    if code2:
        open(V2_PATH, "w").write(code2)
    g3_ok, complaint, g3, probe = gate3_test()
    r = g3_rank(g3, probe)
    if r > best_rank:
        best_rank = r
        best_code = open(V2_PATH).read()
        best_state = (g3_ok, complaint, g3, probe)
open(V2_PATH, "w").write(best_code)
g3_ok, complaint, g3, probe = best_state
print("Gate 3:", "PASS — the new self stands, walks and finishes Level 1 on its own memory" if g3_ok else "FAILED after repairs — the best version was kept", f"({g3_rounds} repair rounds)", "| probe:", probe)
summary.setdefault("gates", {})["gate3"] = {"passed": bool(g3_ok), "repair_rounds": g3_rounds,
                                            "final_status": g3["status"], "detail": g3.get("detail", ""),
                                            "complaint": complaint, "probe": probe,
                                            "best_rank": list(best_rank)}
'''

P4 = P4.replace("__FORMAT_SPEC__", FORMAT_SPEC.strip())

out = []
p5_index = None
for c in cells:
    s = src(c)
    if "LINEAGE_ID = 1" in s:
        set_src(c, s.replace("LINEAGE_ID = 1", "LINEAGE_ID = 6"))  # next run in the series
        s = src(c)
    if "live board rendering" in s:
        s = s.replace('OUT = f"memory_lineage_{LINEAGE_ID}"', 'OUT = f"complete_lineage_{LINEAGE_ID}"')
        s = s.replace("from migration_checks import check_conversion",
                      "from migration_checks import check_conversion, check_notes_evidence")
        set_src(c, s)
    if "make_archive" in s:
        s = s.replace('shutil.make_archive(f"memory_lineage_{LINEAGE_ID}"', 'shutil.make_archive(f"complete_lineage_{LINEAGE_ID}"')
        set_src(c, s + '\nprint("GATES:", summary.get("gates"))\n')
    if "Phase 2: memory writing" in s and "mem_prompt" in s:
        set_src(c, P2)
    elif "Phase 4: rewrite" in s:
        set_src(c, P4)
    elif "Phase 5: converter" in s:
        set_src(c, P5)
        p5_index = len(out)
    out.append(c)
    if p5_index is not None and len(out) == p5_index + 1:
        out.append(code(P5B))

new_nb = {"cells": out, "metadata": nb.get("metadata", {}),
          "nbformat": nb.get("nbformat", 4), "nbformat_minor": nb.get("nbformat_minor", 0)}
json.dump(new_nb, open("colab_complete.ipynb", "w"), indent=1)
print("built colab_complete.ipynb with", len(out), "cells")
