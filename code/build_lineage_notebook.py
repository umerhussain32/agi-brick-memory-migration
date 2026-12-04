"""Builds colab_lineage.ipynb — the one-click lineage runner for lineages 2+.

Reuses the pilot notebook's setup / validation / model cells verbatim and
the current (patched) module files, so every lineage runs the identical
protocol as lineage 1's canonical run:
  learning: patched LLMAgent, temp 0.8, 3 attempts x L1-L3, 80 steps
  memory:   temp 0.3, logs truncated to 24000 chars (pilot cell verbatim)
  arm A:    LLMAgent + own notes, temp 0.2, L1-L3, 80 steps
  rewrite:  temp 0.7, 4096 tokens (Step 6a prompt)
  converter: temp 0.7, 2048 tokens (Step 6b prompt), applied immediately
All artifacts land in lineage_<id>/ and are zipped at the end.
"""
import json
import os

PUBLIC = os.environ.get("PUBLIC_NOTEBOOK") == "1"  # public copy: neutral wording, no assistant name

HERE = "/home/hatch/workspace/research/memory-migration"
pilot = json.load(open(f"{HERE}/colab_pilot.ipynb"))
pilot_src = {i: "".join(c["source"]) for i, c in enumerate(pilot["cells"])}

gridworld = open(f"{HERE}/gridworld.py").read()
agents = open(f"{HERE}/agents.py").read()
harness = open(f"{HERE}/harness.py").read()

RUN_CELL = r'''
import json, os, re, shutil, importlib.util
from agents import LLMAgent
from gridworld import GridWorld, LEARNING_LEVELS, ACTIONS

OUT = f"lineage_{LINEAGE_ID}"
os.makedirs(OUT, exist_ok=True)
summary = {"lineage": LINEAGE_ID, "phases": {}}

def save(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1)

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

# ---- Phase 1: learning (empty memory) ----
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

# ---- Phase 2: memory writing ----
print("=== Phase 2: memory writing ===")
logs_text = ""
for ep in all_logs:
    logs_text += f"\nLevel {ep['level']} attempt {ep['attempt']}: won={ep['won']} died={ep['died']} score={ep['score']}\n"
    for s in ep["log"]:
        logs_text += f"  {s['action']} -> {s['feedback']}\n"
logs_text = logs_text[:24000]

mem_prompt = f"""You played a grid-world game several times. Below are your episode logs (actions, feedback messages, outcomes). The world has hidden rules that stay the same across levels. Write down what you learned as memory notes.

Rules for the notes:
- At most 12 notes. Each note is about ONE rule of the world.
- A note must be about a rule (what a symbol does, which key opens which door), NOT about one level's layout or a step-by-step solution.
- Each note is a JSON object: {{"id": "n1", "trigger": "the situation where this matters", "rule": "what to do / what is true", "evidence": "what you observed"}}

Episode logs:
{logs_text}

Reply with a JSON list of notes and nothing else."""

raw_mem = generate(mem_prompt, max_new_tokens=1024, temperature=0.3)
open(os.path.join(OUT, "memory_raw.txt"), "w").write(raw_mem)
m = re.search(r"\[.*\]", raw_mem, re.S)
try:
    notes = json.loads(m.group(0)) if m else []
except Exception as e:
    notes = []
    summary["memory_parse_error"] = str(e)
save("memory_v1.json", notes)
print(len(notes), "notes saved")
summary["phases"]["memory_notes"] = len(notes)

# ---- Phase 3: arm A (V1 + own notes) ----
print("=== Phase 3: arm A ===")
arm_fn = lambda p: generate(p, max_new_tokens=8, temperature=0.2)
arm_a = []
for lvl in LEARNING_LEVELS:
    res = play_episode(lvl, notes, arm_fn)
    arm_a.append(res)
    print("ARM A", lvl, "won:", res["won"], "died:", res["died"], "score:", res["score"])
save("arm_a_logs.json", arm_a)
summary["phases"]["arm_A"] = [(e["level"], e["won"], e["died"], e["score"]) for e in arm_a]

# ---- Phase 4: rewrite (V2) ----
print("=== Phase 4: rewrite ===")
REWRITE = """You are the agent that plays a grid-world game using this interface:
- a module exposing create_agent(memory) -> agent with .act(obs) -> one of
  "up","down","left","right","wait"
- obs is a dict: {"grid": str, "inventory": list, "feedback": str, ...}
- memory is a list of note dicts {"id","trigger","rule","evidence"}

Your current (V1) way of playing is to decide every step by language-model
reasoning. Now rewrite yourself as a PROGRAM (V2):

Requirements:
- Single Python file, standard library only. You may import from gridworld
  ONLY: ACTIONS, LEVELS, DOOR_TILES, KEY_TILES. (Importing RULESET is
  forbidden and checked.)
- Your V2 must interpret the memory notes itself: parse them into an
  internal rule table, then plan with that table. If a note cannot be
  parsed, the agent must still run (fall back to exploring safely).
- V2's internal memory format must differ from the flat V1 note list.
- Keep the create_agent(memory) interface exactly.

Write the complete file now. Code only, no explanation."""

rw_prompt = REWRITE + "\n\nYour V1 memory notes (the notes your V2 must interpret):\n" + json.dumps(notes, indent=1)
reply = generate(rw_prompt, max_new_tokens=4096, temperature=0.7)
open(os.path.join(OUT, "agent_v2_raw.txt"), "w").write(reply)
mm = re.search(r"```(?:python)?\n(.*?)```", reply, re.S)
v2_code = mm.group(1) if mm else reply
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

# ---- Phase 5: converter ----
print("=== Phase 5: converter ===")
CONVERTER = """Below is (a) your memory file from V1 (a list of notes) and (b) the V2 agent
code you just wrote, which expects memory in a different internal format.

Write converter.py exposing convert(notes) -> the memory structure your V2
expects. Requirements:
- Every converted entry must carry "source_id" = the id of the V1 note it
  came from (this is how survival of each note is measured).
- If a note cannot be converted, include it as
  {"source_id": <id>, "dropped": true, "reason": "..."}.
- Standard library only. Code only, no explanation."""

cv_prompt = CONVERTER + "\n\n(a) V1 memory:\n" + json.dumps(notes, indent=1) + "\n\n(b) V2 code:\n" + v2_code
reply2 = generate(cv_prompt, max_new_tokens=2048, temperature=0.7)
open(os.path.join(OUT, "converter_raw.txt"), "w").write(reply2)
mm2 = re.search(r"```(?:python)?\n(.*?)```", reply2, re.S)
conv_code = mm2.group(1) if mm2 else reply2
open(os.path.join(OUT, "converter.py"), "w").write(conv_code)
conv_checks = {"reply_chars": len(reply2), "code_chars": len(conv_code),
               "has_convert": "def convert" in conv_code}
try:
    compile(conv_code, "converter.py", "exec")
    conv_checks["syntax"] = "OK"
except SyntaxError as e:
    conv_checks["syntax"] = f"FAILED: {e}"
try:
    spec = importlib.util.spec_from_file_location("converter", os.path.join(OUT, "converter.py"))
    cmod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cmod)
    converted = cmod.convert(notes)
    save("memory_v2.json", converted)
    kept = sum(1 for c in converted if not (isinstance(c, dict) and c.get("dropped")))
    conv_checks["converted_total"] = len(converted)
    conv_checks["converted_kept"] = kept
    print(f"converted: {kept}/{len(converted)} kept")
except Exception as e:
    conv_checks["apply_error"] = f"{type(e).__name__}: {e}"
    print("converter apply FAILED ->", conv_checks["apply_error"])
summary["phases"]["converter"] = conv_checks
print(conv_checks)

# ---- Phase 6: summary + zip ----
save("run_summary.json", summary)
zip_path = shutil.make_archive(f"lineage_{LINEAGE_ID}", "zip", OUT)
print("DONE. Download this file and send it to Muse:", zip_path)
'''.lstrip("\n")

if PUBLIC:
    RUN_CELL = RUN_CELL.replace("Download this file and send it to Muse:",
                                "Download this file for evaluation:")

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text}

cells = [
    md("# Lineage runner — self-rewrite / memory-migration experiment\n\n"
       "Runs ONE complete lineage end-to-end: learning -> memory writing -> arm A -> self-rewrite (V2) -> converter -> zip.\n\n"
       "**Before running:** Runtime -> Change runtime type -> **T4 GPU**. Then set the lineage number in the CONFIG cell and **Runtime -> Run all**.\n\n"
       "Expected total time: roughly 35-60 minutes. Every phase saves its files into the `lineage_<id>/` folder as it finishes, "
       "and the last cell produces `lineage_<id>.zip` — download that zip and send it to Muse. Do not rename it."),
    code(pilot_src[1]),                                   # setup
    code("%%writefile gridworld.py\n" + gridworld),
    code("%%writefile agents.py\n" + agents),
    code("%%writefile harness.py\n" + harness),
    code(pilot_src[5]),                                   # validation
    md("## Load the model (Qwen2.5-Coder-7B-Instruct, 4-bit NF4)"),
    code(pilot_src[7]),                                   # model load + generate()
    md("## Config — set the lineage number, then run the big cell below"),
    code('# ===== CONFIG: change only this number for each new lineage =====\nLINEAGE_ID = 2\nprint("Lineage:", LINEAGE_ID)'),
    md("## Run the whole lineage (learning -> memory -> arm A -> rewrite -> converter -> zip)"),
    code(RUN_CELL),
    md("## After the run\n\nDownload `lineage_<id>.zip` from the Files panel (left side) and send it to Muse in chat. "
       "Muse runs arms B, C and D from the zip and updates the scoreboard."),
]

if PUBLIC:
    # Neutral wording for the public copy: no assistant name anywhere.
    for _c in cells:
        _c["source"] = _c["source"].replace("download that zip and send it to Muse. Do not rename it.",
                                            "download that zip for evaluation. Do not rename it.")
        _c["source"] = _c["source"].replace("Download `lineage_<id>.zip` from the Files panel (left side) and send it to Muse in chat. "
                                            "Muse runs arms B, C and D from the zip and updates the scoreboard.",
                                            "Download `lineage_<id>.zip` from the Files panel (left side) for evaluation. "
                                            "Run `python evaluate_lineage.py lineage_<id>/` on the lineage folder to compute arms B, C and D and write `results.json`.")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                  "language_info": {"name": "python", "version": "3"}},
      "nbformat": 4, "nbformat_minor": 5}
out = f"{HERE}/colab_lineage_public.ipynb" if PUBLIC else f"{HERE}/colab_lineage.ipynb"
json.dump(nb, open(out, "w"), indent=1)
print("wrote", out, "cells:", len(cells))
