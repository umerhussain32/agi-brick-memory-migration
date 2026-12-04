"""Build colab_lineage_memory.ipynb from colab_lineage_visual.ipynb.

The memory-module variant (user's proposal): identical visual notebook,
except the player carries a persistent MemoryStore across attempts
(memory_agent.py) and the notes are written from that store. The rewrite,
converter, migration panel and arms phases are untouched, so the module's
effect is isolated to learning + note quality. Output folder/zip are named
memory_lineage_<id> so this series never collides with the visual series.
"""
import json

nb = json.load(open("colab_lineage_visual.ipynb"))
cells = nb["cells"]


def src(c):
    return "".join(c["source"])


def set_src(c, s):
    c["source"] = s.splitlines(keepends=True)


def code(s):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": s.splitlines(keepends=True)}


def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s.splitlines(keepends=True)}


# ---- title
set_src(cells[0], src(cells[0]).replace(
    "# VISUAL lineage runner",
    "# MEMORY-MODULE lineage runner — the player now REMEMBERS across attempts\n"
    "# A persistent memory store (facts, death tiles, visited map) rides along in the player's prompt;\n"
    "# notes are written from that store. Everything after the notes (rewrite, converter, arms) is unchanged.\n#\n# VISUAL lineage runner"))

out = []
inserted_module = False
for c in cells:
    s = src(c)
    # helper cell: memory-prefixed output + import the module
    if "live board rendering" in s:
        s = s.replace('OUT = f"lineage_{LINEAGE_ID}"', 'OUT = f"memory_lineage_{LINEAGE_ID}"')
        s = s.replace("from migration_checks import check_conversion",
                      "from migration_checks import check_conversion\nfrom memory_agent import MemoryStore, MemoryAgent")
        set_src(c, s)
    # phase 8: zip name
    if "make_archive" in s:
        s = s.replace('shutil.make_archive(f"lineage_{LINEAGE_ID}"', 'shutil.make_archive(f"memory_lineage_{LINEAGE_ID}"')
        set_src(c, s)
    out.append(c)
    # insert the memory_agent writefile right after migration_checks writefile
    if not inserted_module and s.startswith("%%writefile migration_checks.py"):
        out.append(code("%%writefile memory_agent.py\n" + open("memory_agent.py").read()))
        out.append(md("## What is different in this notebook\n\n"
                      "The player carries a **persistent memory store** across attempts: verbatim hard facts "
                      "(the world's own words), the exact cells where it died, and a visited map. "
                      "Attempts are no longer amnesiac. Notes are written **from the store**. "
                      "The store is saved as `memory_store.json` inside the lineage folder.\n"))
        inserted_module = True

P1 = r'''
# ---- Phase 1: learning WITH the memory module (no more amnesia) ----
print("=== Phase 1: learning (memory module ON) ===")
store = MemoryStore()

def play_llm_visual(level_id, agent, title, max_steps=80):
    env = GridWorld(level_id)
    obs = env.observe()
    log = []
    show(obs, title)
    while not obs["done"] and obs["steps"] < max_steps:
        action = agent.act(obs)
        if action not in ACTIONS:
            action = "wait"
        obs = env.step(action)
        log.append({"action": action, "feedback": obs["feedback"]})
        show(obs, title, action, obs["feedback"])
        time.sleep(0.3)
    return {"level": level_id, "won": obs["won"], "died": obs["died"],
            "score": obs["score"], "steps": obs["steps"], "log": log}

learn_fn = lambda p: generate(p, max_new_tokens=8, temperature=0.8)
all_logs = []
for lvl in LEARNING_LEVELS:
    for attempt in range(5):
        agent = MemoryAgent(learn_fn, [], store, lvl)
        res = play_llm_visual(lvl, agent, title=f"LEARNING+MEMORY · {lvl} · attempt {attempt+1}")
        res["attempt"] = attempt + 1
        all_logs.append(res)
        store.ingest(lvl, attempt + 1, res)
        save("pilot_logs.json", all_logs)
        print(lvl, "attempt", attempt + 1, "won:", res["won"], "died:", res["died"], "score:", res["score"],
              "| memory now holds:", len(store.facts), "facts,",
              sum(len(v) for v in store.death_tiles.values()), "death tiles",
              "| reflex blocks this attempt:", agent.vetoes)
        time.sleep(0.8)
        if res["won"]:
            break
save("memory_store.json", store.to_dict())
summary["phases"]["learning"] = [(e["level"], e["attempt"], e["won"], e["died"], e["score"]) for e in all_logs]
summary["phases"]["memory_store"] = {"facts": len(store.facts),
                                     "death_tiles": {k: len(v) for k, v in store.death_tiles.items()}}
'''

P2 = r'''
# ---- Phase 2: memory writing — notes written FROM the store ----
print("=== Phase 2: memory writing (from the store) ===")
logs_text = ""
for ep in all_logs:
    logs_text += f"\nLevel {ep['level']} attempt {ep['attempt']}: won={ep['won']} died={ep['died']} score={ep['score']}\n"
    for s in ep["log"]:
        logs_text += f"  {s['action']} -> {s['feedback']}\n"
logs_text = logs_text[:16000]
facts_text = "\n".join(store.facts) or "(no hard facts recorded)"
attempts_text = "; ".join(f"{a['level']} attempt {a['attempt']}: {'WON' if a['won'] else 'died' if a['died'] else 'ran out of time'}" for a in store.attempts)

mem_prompt = f"""You played a grid-world game several times. The world has hidden rules that stay the same across levels. Write down what you learned as memory notes.

Your memory module recorded these HARD FACTS during your attempts (the world's own exact words — base every note on these, and quote the relevant fact in the note's evidence):
{facts_text}

Attempt history: {attempts_text}

Rules for the notes:
- At most 12 notes. Each note is about ONE rule of the world.
- A note must be about a rule (what a symbol does, which key opens which door), NOT about one level's layout or a step-by-step solution.
- Each note is a JSON object: {{"id": "n1", "trigger": "the situation where this matters", "rule": "what to do / what is true", "evidence": "what you observed"}}

Episode logs (for detail):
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
save("memory_store.json", store.to_dict())
print(len(notes), "notes saved")
summary["phases"]["memory_notes"] = len(notes)

rows = "".join(f'<tr><td>{n.get("id","")}</td><td>{n.get("trigger","")}</td><td><b>{n.get("rule","")}</b></td><td>{n.get("evidence","")}</td></tr>' for n in notes)
display(HTML(f'<div style="font-family:system-ui;color:#e6e9ee;background:#151a24;padding:12px;border-radius:10px"><div style="font-size:16px;margin-bottom:6px"><b>🧠 The memory V1 wrote ({len(notes)} notes, from a store of {len(store.facts)} hard facts)</b></div><table style="border-collapse:collapse;font-size:13px" border="1" cellpadding="5"><tr><th>id</th><th>trigger</th><th>rule</th><th>evidence</th></tr>{rows}</table></div>'))
'''

P3 = r'''
# ---- Phase 3: arm A (V1 + own notes + the store) — WATCH ----
print("=== Phase 3: arm A (notes + memory store) ===")
arm_fn = lambda p: generate(p, max_new_tokens=8, temperature=0.2)
arm_a = []
for lvl in LEARNING_LEVELS:
    agent = MemoryAgent(arm_fn, notes, store, lvl)
    res = play_llm_visual(lvl, agent, title=f"ARM A+MEMORY · {lvl}")
    arm_a.append(res)
    print("ARM A", lvl, "won:", res["won"], "died:", res["died"], "score:", res["score"])
    time.sleep(0.8)
save("arm_a_logs.json", arm_a)
summary["phases"]["arm_A"] = [(e["level"], e["won"], e["died"], e["score"]) for e in arm_a]
'''

for c in out:
    s = src(c)
    if "Phase 1: learning (empty memory)" in s:
        set_src(c, P1)
    elif "Phase 2: memory writing" in s and "mem_prompt" in s:
        set_src(c, P2)
    elif "Phase 3: arm A" in s and "play_episode_visual" in s:
        set_src(c, P3)

new_nb = {"cells": out, "metadata": nb.get("metadata", {}),
          "nbformat": nb.get("nbformat", 4), "nbformat_minor": nb.get("nbformat_minor", 0)}
json.dump(new_nb, open("colab_lineage_memory.ipynb", "w"), indent=1)
print("built colab_lineage_memory.ipynb with", len(out), "cells")
