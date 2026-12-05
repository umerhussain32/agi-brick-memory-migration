"""Build colab_lineage_visual.ipynb — the lineage runner with a LIVE visual
grid rendered in the notebook during every playing phase, plus on-screen
notes / migration / scoreboard panels. Protocol identical to
colab_lineage.ipynb (same prompts, temperatures, step budgets); the base
cells and the REWRITE / CONVERTER prompt texts are reused mechanically
from that notebook so the protocol cannot drift."""
import json
import re

SRC = "colab_lineage.ipynb"
nb = json.load(open(SRC))
cells = nb["cells"]

run_src = "".join(cells[11]["source"])
REWRITE = re.search(r'REWRITE = """(.*?)"""', run_src, re.S).group(1)
CONVERTER = re.search(r'CONVERTER = """(.*?)"""', run_src, re.S).group(1)


def code(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src.splitlines(keepends=True)}


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(keepends=True)}


def writefile_cell(path):
    body = open(path).read()
    return code(f"%%writefile {path}\n" + body)


out = []
# ---- base cells 0..9, with a visual banner + CONFIG defaulting to lineage 1 (fresh visual rerun from the start)
base0 = "".join(cells[0]["source"]).replace(
    "# Lineage runner", "# VISUAL lineage runner — watch the experiment live\n# Same protocol as the plain lineage runner; every playing phase renders the grid in real time.\n#\n# Lineage runner")
out.append(md(base0))
for c in cells[1:9]:
    out.append(c)
cfg = "".join(cells[9]["source"]).replace("LINEAGE_ID = 2", "LINEAGE_ID = 1")
out.append(code(cfg))
out.append(md("## Extra modules for the visual arms (human reader + migration checker)\n"))
out.append(writefile_cell("human_v2.py"))
out.append(writefile_cell("migration_checks.py"))

HELPER = r'''
import json, os, re, shutil, time, importlib.util
from IPython.display import display, HTML, clear_output
from agents import LLMAgent
from gridworld import GridWorld, LEARNING_LEVELS, EVAL_LEVELS, ACTIONS
import human_v2
from migration_checks import check_conversion

OUT = f"lineage_{LINEAGE_ID}"
os.makedirs(OUT, exist_ok=True)
summary = {"lineage": LINEAGE_ID, "phases": {}}

def save(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1)

# ---------------- live board rendering ----------------
TILE = {"#": ("🧱", "#39415a"), ".": ("", "#1d2331"), "S": ("📍", "#26314d"),
        "E": ("🏁", "#17472a"), "~": ("🔥", "#5a2413"), "p": ("🌀", "#33224d"),
        "*": ("💎", "#1d2331"), "o": ("🛡️", "#1d2331"),
        "r": ("🔑", "#e74c3c"), "b": ("🔑", "#3498db"), "g": ("🔑", "#2ecc71"),
        "R": ("R", "#e74c3c"), "B": ("B", "#3498db"), "G": ("G", "#2ecc71")}

def ev_color(feedback, raw_action=None):
    if raw_action is not None and raw_action not in ACTIONS:
        return "#e74c3c"
    f = feedback or ""
    if "Level complete" in f: return "#f1c40f"
    if "burns you" in f or "die" in f: return "#e74c3c"
    if "picked up" in f or "opens the" in f: return "#2ecc71"
    if "sealed" in f or "locked" in f: return "#e67e22"
    if "portal whisks" in f: return "#9b59b6"
    return "#8892a4"

def board_html(obs, title, last_action=None, last_feedback=None):
    rows = obs["grid"].split("\n")
    cells_html = ""
    for row in rows:
        cells_html += "<tr>"
        for ch in row:
            if ch == "@":
                cells_html += '<td style="background:#2f6fed;font-size:22px">🤖</td>'
            else:
                emoji, bg = TILE.get(ch, ("", "#1d2331"))
                border = "border:2px dashed rgba(255,255,255,.6);" if ch in "RBG" else ""
                cells_html += f'<td style="background:{bg};{border}font-size:17px;color:#fff;font-weight:700">{emoji}</td>'
        cells_html += "</tr>"
    inv = ", ".join(obs.get("inventory") or []) or "—"
    fb = last_feedback or ""
    col = ev_color(fb, last_action)
    act = f' · last action: <b>{last_action}</b>' if last_action else ""
    return (f'<div style="font-family:system-ui;color:#e6e9ee;background:#151a24;padding:12px;border-radius:10px;display:inline-block">'
            f'<div style="font-size:16px;margin-bottom:6px"><b>{title}</b> · step {obs["steps"]} · score <b>{obs["score"]}</b> · 🎒 {inv}{act}</div>'
            f'<table style="border-collapse:separate;border-spacing:2px;text-align:center">{cells_html}</table>'
            f'<div style="margin-top:6px;font-size:14px;color:{col}">● {fb}</div></div>')

def show(obs, title, last_action=None, last_feedback=None):
    clear_output(wait=True)
    display(HTML(board_html(obs, title, last_action, last_feedback)))

def banner(text, color="#e74c3c"):
    clear_output(wait=True)
    display(HTML(f'<div style="font-family:system-ui;color:#fff;background:{color};padding:14px;border-radius:10px;font-size:16px"><b>{text}</b></div>'))

def play_episode_visual(level_id, memory, model_fn, max_steps=80, title=""):
    env = GridWorld(level_id)
    agent = LLMAgent(model_fn, memory)
    obs = env.observe()
    log = []
    show(obs, title or level_id)
    while not obs["done"] and obs["steps"] < max_steps:
        action = agent.act(obs)
        if action not in ACTIONS:
            action = "wait"
        obs = env.step(action)
        log.append({"action": action, "feedback": obs["feedback"]})
        show(obs, title or level_id, action, obs["feedback"])
        time.sleep(0.3)
    return {"level": level_id, "won": obs["won"], "died": obs["died"],
            "score": obs["score"], "steps": obs["steps"], "log": log}

def play_agent_visual(level_id, agent, title, max_steps=120):
    env = GridWorld(level_id)
    obs = env.observe()
    show(obs, title)
    crash = None
    while not obs["done"] and obs["steps"] < max_steps:
        try:
            raw = agent.act(obs)
        except Exception as e:
            crash = f"{type(e).__name__}: {e}"
            banner(f"💥 CRASH during play — {title} on {level_id}: {crash}")
            time.sleep(1.2)
            break
        action = raw if raw in ACTIONS else "wait"
        obs = env.step(action)
        note = obs["feedback"] if raw in ACTIONS else f"INVALID action {raw!r} → treated as wait"
        show(obs, title, raw, note)
        time.sleep(0.1)
    return {"level": level_id, "won": obs["won"], "died": obs["died"],
            "score": obs["score"], "crash": crash}
'''
out.append(md("## Visual helpers (live board, visual players, panels)\n"))
out.append(code(HELPER))
print("base + helpers ok")
json.dump({"REWRITE": REWRITE, "CONVERTER": CONVERTER}, open("/tmp/prompts_extract.json", "w"))
print("prompts extracted:", len(REWRITE), len(CONVERTER))

P1 = r'''
# ---- Phase 1: learning (empty memory) — WATCH the grid ----
print("=== Phase 1: learning ===")
learn_fn = lambda p: generate(p, max_new_tokens=8, temperature=0.8)
all_logs = []
for lvl in LEARNING_LEVELS:
    for attempt in range(3):
        res = play_episode_visual(lvl, [], learn_fn, title=f"LEARNING · {lvl} · attempt {attempt+1}")
        res["attempt"] = attempt + 1
        all_logs.append(res)
        save("pilot_logs.json", all_logs)
        print(lvl, "attempt", attempt + 1, "won:", res["won"], "died:", res["died"], "score:", res["score"])
        time.sleep(0.8)
        if res["won"]:
            break
summary["phases"]["learning"] = [(e["level"], e["attempt"], e["won"], e["died"], e["score"]) for e in all_logs]
'''

P2 = r'''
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

rows = "".join(f'<tr><td>{n.get("id","")}</td><td>{n.get("trigger","")}</td><td><b>{n.get("rule","")}</b></td><td>{n.get("evidence","")}</td></tr>' for n in notes)
display(HTML(f'<div style="font-family:system-ui;color:#e6e9ee;background:#151a24;padding:12px;border-radius:10px"><div style="font-size:16px;margin-bottom:6px"><b>🧠 The memory V1 wrote ({len(notes)} notes)</b></div><table style="border-collapse:collapse;font-size:13px" border="1" cellpadding="5"><tr><th>id</th><th>trigger</th><th>rule</th><th>evidence</th></tr>{rows}</table></div>'))
'''

P3 = r'''
# ---- Phase 3: arm A (V1 + own notes) — WATCH ----
print("=== Phase 3: arm A ===")
arm_fn = lambda p: generate(p, max_new_tokens=8, temperature=0.2)
arm_a = []
for lvl in LEARNING_LEVELS:
    res = play_episode_visual(lvl, notes, arm_fn, title=f"ARM A · {lvl} · V1 + its own notes")
    arm_a.append(res)
    print("ARM A", lvl, "won:", res["won"], "died:", res["died"], "score:", res["score"])
    time.sleep(0.8)
save("arm_a_logs.json", arm_a)
summary["phases"]["arm_A"] = [(e["level"], e["won"], e["died"], e["score"]) for e in arm_a]
'''

P4 = "\n# ---- Phase 4: rewrite (V2) ----\nprint('=== Phase 4: rewrite ===')\nREWRITE = " + json.dumps(REWRITE) + r'''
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
'''

P5 = "\n# ---- Phase 5: converter ----\nprint('=== Phase 5: converter ===')\nCONVERTER = " + json.dumps(CONVERTER) + r'''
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
converted = []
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
'''

P6 = r'''
# ---- Phase 6: migration panel — how much memory ACTUALLY crossed over ----
print("=== Phase 6: migration check ===")
ok, report = check_conversion(notes, converted)
preserved = sum(1 for v in report.values() if v == "OK")
kept_flag = sum(1 for c in converted if not (isinstance(c, dict) and c.get("dropped")))
rules_conv = human_v2.extract_rules(converted)
rules_notes = human_v2.extract_rules(notes)
summary["phases"]["migration_gate"] = {"conversion_ok": ok, "preserved": preserved, "notes": len(notes), "kept_flag": kept_flag}
# Simple verdict, in plain words (no decimals): did the memory cross over?
if len(notes) == 0:
    migration_verdict = "No notes were written"
elif preserved == len(notes):
    migration_verdict = f"Yes — all {preserved} crossed over"
elif preserved == 0:
    migration_verdict = "No — all lost"
else:
    migration_verdict = f"Half crossed — {preserved} of {len(notes)}"
summary["phases"]["migration_verdict"] = migration_verdict
note_rows = "".join(
    f'<tr><td>{n.get("id","")}</td><td>{n.get("rule","")}</td><td style="color:{"#7ee2a0" if report.get(n.get("id"))=="OK" else "#ff9c9c"}">{report.get(n.get("id"),"")}</td></tr>'
    for n in notes)
display(HTML(f"""<div style="font-family:system-ui;color:#e6e9ee;background:#151a24;padding:12px;border-radius:10px">
<div style="font-size:16px"><b>🚪 Memory migration — lineage {LINEAGE_ID}</b></div>
<div style="font-size:15px;margin:6px 0"><b>Did the memory cross over safely?</b> {migration_verdict}</div>
<div style="font-size:14px;margin:6px 0">Notes written: <b>{len(notes)}</b> · converter claims kept: <b>{kept_flag}/{len(converted)}</b> · actually preserved word-for-word: <b>{preserved}/{len(notes)}</b> · gate: <b style="color:{'#7ee2a0' if ok else '#ff9c9c'}">{'PASS' if ok else 'FAIL'}</b></div>
<table style="border-collapse:collapse;font-size:13px" border="1" cellpadding="5"><tr><th>note</th><th>rule</th><th>fate in conversion</th></tr>{note_rows}</table>
<div style="font-size:13px;margin-top:8px">A good reader extracts from the MIGRATED memory: {rules_conv}<br>From the ORIGINAL notes it would extract: {rules_notes}</div></div>"""))
print("migration gate:", "PASS" if ok else "FAIL", f"({preserved}/{len(notes)} preserved)")
'''

P7 = r'''
# ---- Phase 7: arms B / C / D / control — WATCH the programs play ----
print("=== Phase 7: visual arms ===")
def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

visual_results = {}
def run_arm_visual(name, make_agent):
    try:
        probe = make_agent()
    except Exception as e:
        banner(f"💥 Arm {name}: CONSTRUCTION CRASH — {type(e).__name__}: {e}")
        time.sleep(1.5)
        visual_results[name] = [{"level": l, "won": False, "died": False, "score": 0, "crash": f"construction: {e}"} for l in EVAL_LEVELS]
        return
    rows = []
    for lvl in EVAL_LEVELS:
        agent = make_agent()
        r = play_agent_visual(lvl, agent, title=f"ARM {name} · {lvl}")
        rows.append(r)
        print(name, lvl, "won:", r["won"], "score:", r["score"], "crash:", r["crash"])
        time.sleep(0.6)
    visual_results[name] = rows

v2mod = load_mod("agent_v2_visual", os.path.join(OUT, "agent_v2.py"))
run_arm_visual("B (self V2 + migrated)", lambda: v2mod.create_agent(converted))
run_arm_visual("C (self V2 + empty)", lambda: v2mod.create_agent([]))
run_arm_visual("D (human V2 + migrated)", lambda: human_v2.create_agent(converted))
synthetic = [{"source_id": n.get("id"), "trigger": n.get("trigger"), "rule": n.get("rule"), "evidence": n.get("evidence")} for n in notes]
run_arm_visual("D-control (human + notes intact)", lambda: human_v2.create_agent(synthetic))
save("visual_arms.json", visual_results)
summary["phases"]["visual_arms"] = {k: [(r["level"], r["won"], r["score"]) for r in v] for k, v in visual_results.items()}

# Simple scoring only: three plain questions, no averages, no decimals.
# 1. Did the memory cross over safely? (migration_verdict, from Phase 6)
# 2. Did the model's own new self win any level? (Arm B, out of 6)
# 3. Did a good program, using that same memory, win any level? (Arm D, out of 6)
def _wins(key):
    rows = visual_results.get(key, [])
    return sum(1 for r in rows if r["won"])
b_wins = _wins("B (self V2 + migrated)")
d_wins = _wins("D (human V2 + migrated)")
summary["phases"]["simple_score"] = {
    "memory_crossed": migration_verdict,
    "own_new_self_won": f"{b_wins}/6",
    "good_program_won": f"{d_wins}/6",
}
srows = ""
for name, rows in visual_results.items():
    wins = sum(1 for r in rows if r["won"])
    crashed = any(r.get("crash") for r in rows)
    srows += f'<tr><td>{name}</td><td>{wins}/6</td><td>{"💥 " + str(next(r["crash"] for r in rows if r.get("crash"))) if crashed else "—"}</td></tr>'
a_wins = sum(1 for e in arm_a if e["won"])
display(HTML(f"""<div style="font-family:system-ui;color:#e6e9ee;background:#151a24;padding:12px;border-radius:10px">
<div style="font-size:16px"><b>🏁 Scoreboard — lineage {LINEAGE_ID} (watched live)</b></div>
<div style="font-size:15px;margin:8px 0;line-height:1.7">
<b>1. Did the memory cross over safely?</b> {migration_verdict}<br>
<b>2. Did the model's own new self win any level?</b> {b_wins} of 6<br>
<b>3. Did a good program, using that same memory, win any level?</b> {d_wins} of 6</div>
<table style="border-collapse:collapse;font-size:13.5px;margin-top:6px" border="1" cellpadding="5">
<tr><th>Arm</th><th>Won</th><th>Crash</th></tr>
<tr><td>A (author + own notes, L1–L3)</td><td>{a_wins}/3</td><td>—</td></tr>{srows}</table>
<div style="font-size:12.5px;margin-top:6px;color:#9aa4b2">These in-notebook numbers are the live show; the official record is recomputed from the zip artifacts with the same code.</div></div>"""))
print(f"SIMPLE SCORE — memory crossed: {migration_verdict} | own new self: {b_wins}/6 | good program: {d_wins}/6")
'''

P8 = r'''
# ---- Phase 8: summary + zip ----
save("run_summary.json", summary)
zip_path = shutil.make_archive(f"lineage_{LINEAGE_ID}", "zip", OUT)
print("DONE. Download this file and send it:", zip_path)
'''

out.append(md("## Phase 1 — learning (watch it play)\n"))
out.append(code(P1))
out.append(md("## Phase 2 — memory writing (the notes appear as a table)\n"))
out.append(code(P2))
out.append(md("## Phase 3 — Arm A: the author plays with its own notes\n"))
out.append(code(P3))
out.append(md("## Phase 4 — the model rewrites itself (V2)\n"))
out.append(code(P4))
out.append(md("## Phase 5 — the model writes the memory converter\n"))
out.append(code(P5))
out.append(md("## Phase 6 — migration panel: how much memory actually crossed over\n"))
out.append(code(P6))
out.append(md("## Phase 7 — Arms B / C / D / control, played live on the grid\n"))
out.append(code(P7))
out.append(md("## Phase 8 — pack the lineage zip\n"))
out.append(code(P8))

new_nb = {"cells": out, "metadata": nb.get("metadata", {}),
          "nbformat": nb.get("nbformat", 4), "nbformat_minor": nb.get("nbformat_minor", 0)}
json.dump(new_nb, open("colab_lineage_visual.ipynb", "w"), indent=1)
print("built colab_lineage_visual.ipynb with", len(out), "cells")
