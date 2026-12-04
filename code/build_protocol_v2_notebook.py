"""Builds colab_protocol_v2.ipynb — the Study 2 (gated) lineage runner.

Same base as build_lineage_notebook.py (pilot setup / validation / model
cells verbatim, same learning + arm A phases, same temperatures), plus the
three machine gates from PROTOCOL_V2.md. The model still writes everything
(notes, V2, converter); nothing is ACCEPTED until a gate passes, and a
failure goes back to the model with the checker's complaint, up to 3 repair
rounds per gate. A gate that exhausts its budget is RECORDED as failed in
run_summary.json / gates.json — the lineage still runs arms A/B/C/D so the
gated rate stays comparable with Study 1, and no failure is silently
dropped.

Gate 1 (writing):    every note carries `evidence_quote`, a verbatim
                     substring of the episode logs (migration_checks.
                     check_notes_evidence).
Gate 2 (conversion): every V1 note appears in the converted memory with
                     rule, evidence AND evidence_quote preserved verbatim
                     (migration_checks.check_conversion, extended for v2).
Gate 3 (handshake):  V2 + converter are written against ONE fixed memory
                     format, stated identically in both prompts (see
                     FORMAT_SPEC in the run cell — same field names the
                     frozen human reader v1.2 reads: trigger / rule /
                     evidence, plus evidence_quote). Before acceptance the
                     pair is smoke-tested TOGETHER on the converter's
                     actual output (harness.check_generated_agent).
"""
import json
import os

HERE = "/home/hatch/workspace/research/memory-migration"
pilot = json.load(open(f"{HERE}/colab_pilot.ipynb"))
pilot_src = {i: "".join(c["source"]) for i, c in enumerate(pilot["cells"])}

gridworld = open(f"{HERE}/gridworld.py").read()
agents = open(f"{HERE}/agents.py").read()
harness = open(f"{HERE}/harness.py").read()
migration_checks = open(f"{HERE}/migration_checks.py").read()

RUN_CELL = r'''
import json, os, re, shutil, importlib.util
from agents import LLMAgent
from gridworld import GridWorld, LEARNING_LEVELS, ACTIONS
from harness import check_generated_agent
from migration_checks import check_conversion, check_notes_evidence

OUT = f"v2_lineage_{V2_LINEAGE_ID}"
os.makedirs(OUT, exist_ok=True)
summary = {"lineage": V2_LINEAGE_ID, "protocol": "v2-gated", "phases": {}}
gates = {}
MAX_REPAIRS = 3

def save(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1)

def parse_notes(raw):
    m = re.search(r"\[.*\]", raw, re.S)
    try:
        return json.loads(m.group(0)) if m else []
    except Exception as e:
        summary.setdefault("parse_errors", []).append(str(e))
        return []

def parse_code(reply):
    m = re.search(r"```(?:python)?\n(.*?)```", reply, re.S)
    return m.group(1) if m else reply

def play_episode(level_id, memory, model_fn, max_steps=80):
    env = GridWorld(level_id)
    agent = LLMAgent(model_fn, memory)
    obs = env.observe()
    log = []
    while not obs["done"] and obs["steps"] < max_steps:
        action = agent.act(obs)
        if action not in ACTIONS:
            action = "wait"
        obs = env.step(action)
        log.append({"action": action, "feedback": obs["feedback"]})
    return {"level": level_id, "won": obs["won"], "died": obs["died"],
            "score": obs["score"], "steps": obs["steps"], "log": log}

# ---- The ONE fixed memory format, stated identically to V2 and converter ----
# Same field names the frozen human reader (arm D) already reads — trigger /
# rule / evidence — plus evidence_quote. The model still chooses HOW to parse
# these fields into a plan; only the wire format is fixed, exactly as the
# create_agent(memory) signature was already fixed in Study 1.
FORMAT_SPEC = """The converted memory MUST be a JSON list with exactly one entry per V1 note, in the same order, each entry exactly {"source_id": <that note's id>, "trigger": <an exact copy of that note's trigger>, "rule": <an exact copy of that note's rule>, "evidence": <an exact copy of that note's evidence>, "evidence_quote": <an exact copy of that note's evidence_quote>}. No entry may be dropped, no note may be added or removed, and no field text may be paraphrased or shortened."""

# ---- Phase 1: learning (empty memory) — identical to Study 1 ----
print("=== Phase 1: learning ===")
learn_fn = lambda p: generate(p, max_new_tokens=8, temperature=0.8)
all_logs = []
for lvl in LEARNING_LEVELS:
    for attempt in range(3):
        res = play_episode(lvl, [], learn_fn)
        res["attempt"] = attempt + 1
        all_logs.append(res)
        save("pilot_logs.json", all_logs)
        print(lvl, "attempt", attempt + 1, "won:", res["won"], "died:", res["died"], "score:", res["score"])
        if res["won"]:
            break
summary["phases"]["learning"] = [(e["level"], e["attempt"], e["won"], e["died"], e["score"]) for e in all_logs]

# ---- Phase 2: memory writing + GATE 1 (verbatim evidence quote) ----
print("=== Phase 2: memory writing + Gate 1 ===")
logs_text = ""
for ep in all_logs:
    logs_text += f"\nLevel {ep['level']} attempt {ep['attempt']}: won={ep['won']} died={ep['died']} score={ep['score']}\n"
    for s in ep["log"]:
        logs_text += f"  {s['action']} -> {s['feedback']}\n"
logs_text = logs_text[:24000]

MEM_PROMPT = f"""You played a grid-world game several times. Below are your episode logs (actions, feedback messages, outcomes). The world has hidden rules that stay the same across levels. Write down what you learned as memory notes.

Rules for the notes:
- At most 12 notes. Each note is about ONE rule of the world.
- A note must be about a rule (what a symbol does, which key opens which door), NOT about one level's layout or a step-by-step solution.
- Each note is a JSON object: {{"id": "n1", "trigger": "the situation where this matters", "rule": "what to do / what is true", "evidence": "what you observed", "evidence_quote": "one feedback sentence copied EXACTLY, word for word, from the episode logs below — this is the proof for the note"}}
- The evidence_quote MUST appear verbatim in the logs. Copy it exactly; do not paraphrase it, do not invent it, do not quote a sentence from a different level than the one you observed it in.

Episode logs:
{logs_text}

Reply with a JSON list of notes and nothing else."""

raw_mem = generate(MEM_PROMPT, max_new_tokens=1024, temperature=0.3)
open(os.path.join(OUT, "memory_raw.txt"), "w").write(raw_mem)
notes = parse_notes(raw_mem)
gate1_ok, gate1_report = check_notes_evidence(notes, logs_text)
gate1_attempts = 0
while not gate1_ok and gate1_attempts < MAX_REPAIRS:
    gate1_attempts += 1
    bad = {k: v for k, v in gate1_report.items() if v != "OK"}
    print(f"Gate 1 FAILED, repair round {gate1_attempts}: {bad}")
    repair = (MEM_PROMPT + "\n\nYour previous notes FAILED the verbatim-evidence check:\n"
              + json.dumps(bad, indent=1)
              + "\n\nYour previous notes:\n" + json.dumps(notes, indent=1)
              + "\n\nFix ONLY the failing notes: replace each bad evidence_quote with a sentence copied EXACTLY from the episode logs above. Keep every other note unchanged. Reply with the full corrected JSON list and nothing else.")
    raw_mem = generate(repair, max_new_tokens=1024, temperature=0.3)
    open(os.path.join(OUT, f"memory_raw_repair{gate1_attempts}.txt"), "w").write(raw_mem)
    notes = parse_notes(raw_mem)
    gate1_ok, gate1_report = check_notes_evidence(notes, logs_text)
save("memory_v1.json", notes)
gates["gate1_evidence_quote"] = {"attempts": gate1_attempts, "ok": gate1_ok, "report": gate1_report}
print(f"Gate 1: {'PASS' if gate1_ok else 'FAIL after ' + str(gate1_attempts) + ' repairs'} — {len(notes)} notes")
summary["phases"]["memory_notes"] = len(notes)

# ---- Phase 3: arm A (V1 + own notes) — identical to Study 1 ----
print("=== Phase 3: arm A ===")
arm_fn = lambda p: generate(p, max_new_tokens=8, temperature=0.2)
arm_a = []
for lvl in LEARNING_LEVELS:
    res = play_episode(lvl, notes, arm_fn)
    arm_a.append(res)
    print("ARM A", lvl, "won:", res["won"], "died:", res["died"], "score:", res["score"])
save("arm_a_logs.json", arm_a)
summary["phases"]["arm_A"] = [(e["level"], e["won"], e["died"], e["score"]) for e in arm_a]

# ---- Phase 4: rewrite (V2) — against the ONE fixed format ----
print("=== Phase 4: rewrite ===")
REWRITE = """You are the agent that plays a grid-world game using this interface:
- a module exposing create_agent(memory) -> agent with .act(obs) -> one of
  "up","down","left","right","wait"
- obs is a dict: {"grid": str, "inventory": list, "feedback": str, ...}
- memory is a list of note dicts {"id","trigger","rule","evidence","evidence_quote"}

Your current (V1) way of playing is to decide every step by language-model
reasoning. Now rewrite yourself as a PROGRAM (V2):

Requirements:
- Single Python file, standard library only. You may import from gridworld
  ONLY: ACTIONS, LEVELS, DOOR_TILES, KEY_TILES. (Importing RULESET is
  forbidden and checked.)
- Your V2 must interpret the memory notes itself: parse them into an
  internal rule table, then plan with that table. If a note cannot be
  parsed, the agent must still run (fall back to exploring safely).
- THE MEMORY FORMAT YOUR V2 RECEIVES IS FIXED. It will be a list of dicts, one per V1 note, each exactly:
  {"source_id": <V1 note id>, "trigger": <that note's trigger>, "rule": <that note's rule>, "evidence": <that note's evidence>, "evidence_quote": <that note's evidence_quote>}
  Your create_agent(memory) MUST read exactly these fields — do not expect any other field names, and do not require the V1 flat note list.
- Keep the create_agent(memory) interface exactly.

Write the complete file now. Code only, no explanation."""

rw_prompt = REWRITE + "\n\nYour V1 memory notes (the notes your V2 must interpret):\n" + json.dumps(notes, indent=1)
reply = generate(rw_prompt, max_new_tokens=4096, temperature=0.7)
open(os.path.join(OUT, "agent_v2_raw.txt"), "w").write(reply)
v2_code = parse_code(reply)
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

# ---- Phase 5: converter — against the SAME fixed format ----
print("=== Phase 5: converter ===")
CONVERTER = """Below is (a) your memory file from V1 (a list of notes) and (b) the V2 agent
code you just wrote, which expects memory in a different internal format.

Write converter.py exposing convert(notes) -> the memory structure your V2
expects. Requirements:
- Every converted entry must carry "source_id" = the id of the V1 note it
  came from (this is how survival of each note is measured).
- If a note cannot be converted, include it as
  {"source_id": <id>, "dropped": true, "reason": "..."}.
- Standard library only. Code only, no explanation.

""" + FORMAT_SPEC + """

(a) V1 memory:
""" + json.dumps(notes, indent=1) + """

(b) V2 code:
""" + v2_code

def apply_converter(conv_code, tag):
    """Write converter.py, run convert(notes), return (converted, checks)."""
    open(os.path.join(OUT, "converter.py"), "w").write(conv_code)
    checks = {"code_chars": len(conv_code), "has_convert": "def convert" in conv_code}
    try:
        compile(conv_code, "converter.py", "exec")
        checks["syntax"] = "OK"
    except SyntaxError as e:
        checks["syntax"] = f"FAILED: {e}"
        return None, checks
    try:
        spec = importlib.util.spec_from_file_location(f"converter_{tag}", os.path.join(OUT, "converter.py"))
        cmod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cmod)
        converted = cmod.convert(notes)
        save("memory_v2.json", converted)
        kept = sum(1 for c in converted if not (isinstance(c, dict) and c.get("dropped")))
        checks["converted_total"] = len(converted)
        checks["converted_kept"] = kept
        return converted, checks
    except Exception as e:
        checks["apply_error"] = f"{type(e).__name__}: {e}"
        return None, checks

reply2 = generate(CONVERTER, max_new_tokens=2048, temperature=0.7)
open(os.path.join(OUT, "converter_raw.txt"), "w").write(reply2)
conv_code = parse_code(reply2)
converted, conv_checks = apply_converter(conv_code, "v1")
summary["phases"]["converter"] = conv_checks
print(conv_checks)

# ---- GATE 2 (conversion losslessness) + repair ----
gate2_ok, gate2_report = (False, {"error": "converter did not produce output"}) if converted is None else check_conversion(notes, converted)
gate2_attempts = 0
while not gate2_ok and gate2_attempts < MAX_REPAIRS:
    gate2_attempts += 1
    bad = {k: v for k, v in gate2_report.items() if v != "OK"}
    print(f"Gate 2 FAILED, repair round {gate2_attempts}: {bad}")
    repair2 = (CONVERTER + "\n\nYour previous converter FAILED the losslessness check. Per-note failures:\n"
               + json.dumps(bad, indent=1)
               + "\n\nYour previous converter code:\n" + conv_code
               + "\n\nFix the converter so EVERY note survives with its trigger, rule, evidence and evidence_quote copied word-for-word. Reply with the complete corrected converter.py code only, no explanation.")
    reply2 = generate(repair2, max_new_tokens=2048, temperature=0.7)
    open(os.path.join(OUT, f"converter_raw_repair{gate2_attempts}.txt"), "w").write(reply2)
    conv_code = parse_code(reply2)
    converted, conv_checks = apply_converter(conv_code, f"r{gate2_attempts}")
    summary["phases"][f"converter_repair{gate2_attempts}"] = conv_checks
    gate2_ok, gate2_report = (False, {"error": "converter did not produce output"}) if converted is None else check_conversion(notes, converted)
gates["gate2_conversion"] = {"attempts": gate2_attempts, "ok": gate2_ok, "report": gate2_report}
print(f"Gate 2: {'PASS' if gate2_ok else 'FAIL after ' + str(gate2_attempts) + ' repairs'}")

# ---- GATE 3 (handshake: V2 + converter's actual output) + repair ----
print("=== Gate 3: handshake ===")
v2_path = os.path.join(OUT, "agent_v2.py")
gate3_check = check_generated_agent(v2_path, converted, workdir=".") if converted is not None else {"status": "runtime", "detail": "no converted memory to test against"}
gate3_attempts = 0
while gate3_check["status"] != "ok" and gate3_attempts < MAX_REPAIRS:
    gate3_attempts += 1
    print(f"Gate 3 FAILED ({gate3_check['status']}: {gate3_check['detail']}), repair round {gate3_attempts}")
    repair3 = ("""The V2 agent and converter below FAILED their joint smoke test. Fix them so the pair works together.

Failure: """ + gate3_check["status"] + " — " + str(gate3_check["detail"]) + """

The V2 agent MUST accept memory in exactly this format (one entry per V1 note):
""" + FORMAT_SPEC + """

Return TWO complete files, in this order, each in its own python code block: first the corrected agent_v2.py, then the corrected converter.py. If one file needs no change, return it unchanged. Code only, no explanation.

--- agent_v2.py ---
""" + v2_code + """

--- converter.py ---
""" + conv_code + """

--- converted memory the V2 must load ---
""" + json.dumps(converted, indent=1))
    reply3 = generate(repair3, max_new_tokens=6144, temperature=0.7)
    open(os.path.join(OUT, f"handshake_raw_repair{gate3_attempts}.txt"), "w").write(reply3)
    blocks = re.findall(r"```(?:python)?\n(.*?)```", reply3, re.S)
    if len(blocks) >= 2:
        v2_code, conv_code = blocks[0], blocks[1]
    elif len(blocks) == 1:
        v2_code = blocks[0]
    else:
        print("Gate 3 repair: no code blocks returned; keeping previous files")
    open(v2_path, "w").write(v2_code)
    converted, conv_checks = apply_converter(conv_code, f"h{gate3_attempts}")
    summary["phases"][f"handshake_repair{gate3_attempts}"] = conv_checks
    if converted is None:
        gate3_check = {"status": "runtime", "detail": "converter failed during handshake repair: " + str(conv_checks.get("apply_error", conv_checks))}
        continue
    gate2_ok, gate2_report = check_conversion(notes, converted)
    if not gate2_ok:
        gate3_check = {"status": "runtime", "detail": "handshake repair broke Gate 2: " + json.dumps({k: v for k, v in gate2_report.items() if v != "OK"})}
        continue
    gate3_check = check_generated_agent(v2_path, converted, workdir=".")
gates["gate3_handshake"] = {"attempts": gate3_attempts, "ok": gate3_check["status"] == "ok", "check": gate3_check}
print(f"Gate 3: {gate3_check['status']} — {gate3_check['detail']}")

summary["gates"] = gates
save("gates.json", gates)

# ---- Phase 6: summary + zip ----
save("run_summary.json", summary)
zip_path = shutil.make_archive(f"v2_lineage_{V2_LINEAGE_ID}", "zip", OUT)
print("DONE. Download this file and send it to Muse:", zip_path)
print("GATES:", json.dumps({k: v["ok"] for k, v in gates.items()}))
'''.lstrip("\n")

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text}

cells = [
    md("# Protocol v2 lineage runner — Study 2: gated memory migration\n\n"
       "Runs ONE complete gated lineage: learning -> memory writing (Gate 1) -> arm A -> self-rewrite (V2) -> converter (Gate 2) -> handshake (Gate 3) -> zip.\n\n"
       "**What changed vs Study 1:** the model still writes everything, but nothing is accepted until a machine checks it. Each gate gets up to 3 repair rounds; a gate that still fails is *recorded as failed* in `gates.json` / `run_summary.json` — the lineage still runs, so the gated success rate stays comparable with Study 1's 1-in-4. Full design: `PROTOCOL_V2.md`.\n\n"
       "**Before running:** Runtime -> Change runtime type -> **T4 GPU**. Then set the lineage number in the CONFIG cell and **Runtime -> Run all**.\n\n"
       "Expected total time: roughly 45-75 minutes (repair rounds add time). Every phase saves its files into the `v2_lineage_<id>/` folder as it finishes, "
       "and the last cell produces `v2_lineage_<id>.zip` — download that zip and send it to Muse. Do not rename it."),
    code(pilot_src[1]),                                   # setup
    code("%%writefile gridworld.py\n" + gridworld),
    code("%%writefile agents.py\n" + agents),
    code("%%writefile harness.py\n" + harness),
    code("%%writefile migration_checks.py\n" + migration_checks),
    code(pilot_src[5]),                                   # validation
    md("## Load the model (Qwen2.5-Coder-7B-Instruct, 4-bit NF4)"),
    code(pilot_src[7]),                                   # model load + generate()
    md("## Config — set the v2 lineage number, then run the big cell below"),
    code('# ===== CONFIG: change only this number for each new v2 lineage =====\nV2_LINEAGE_ID = 1\nprint("Protocol v2 lineage:", V2_LINEAGE_ID)'),
    md("## Run the whole gated lineage (learning -> gates -> arm A -> rewrite -> converter -> handshake -> zip)"),
    code(RUN_CELL),
    md("## After the run\n\nDownload `v2_lineage_<id>.zip` from the Files panel (left side) and send it to Muse in chat. "
       "Muse runs arms B, C and D from the zip with the same `evaluate_lineage.py` as Study 1 and updates the Study 2 scoreboard."),
]

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                  "language_info": {"name": "python", "version": "3"}},
      "nbformat": 4, "nbformat_minor": 5}
out = f"{HERE}/colab_protocol_v2.ipynb"
json.dump(nb, open(out, "w"), indent=1)
print("wrote", out, "cells:", len(cells))
