"""Builds the Life 12 RESUME copy of the Gemini VNext2 book.

The original book is untouched. The copy adds ONE cell, immediately
before the Setup cell: it carries Life 12's saved phase state (from the
filed run of 2026-12-05) as an embedded zip, writes it as lineage.zip
and extracts it - so every finished phase (learning, notes, audit,
Arm A, migration, probe, ablation, Arm B) is skipped by its own file
checks and ONLY the missing exam plays run: arms C, D and E in Phase 6,
then the check plays (Phase 6g). Life 12 stopped cleanly after Arm B
when the day budget ended; Arm C was cut after 3 of its 9 plays (all
L1, third cut at step 30) and its partial plays were never saved;
D and E never played. Arm B's scores are CARRIED in the restored
arms.json, never replayed; the summary then computes B_beats_C from
carried B (2 of 9) against the new C.

checks.json IS restored (Life 10 precedent): Life 12's checks.json
carries a genuinely run, VALID ablation ({"ran": true, "valid": true,
"score": -40}) against Life 12's own shell. phase_arms runs the
ablation only if "ablation" is not in checks.

THE LADDER (new in this resume - read this before touching it):
Life 12's practice2.json does NOT exist. The filed traces prove the
practice ladder never ran: prompts_log.jsonl carries NO "practice"
tag, there are no shell_lgen files, and the step2-tagged plays are
exactly the probe (36 steps, won 74) plus its Q gate (40/40/7/40,
matching checks2's Q1-Q4 marks). The budget stop hit Phase 5b before
the V1 bar was saved, the cell printed STOPPED CLEANLY, and execution
continued to Phase 6 - which is how Arm B played with the probe-winning
shell as the exam body. The resume therefore SEEDS a practice2.json
marked done, with an explicit decision string saying the ladder never
ran and the probe-winning shell is kept as the exam body. This is a
documented skip, NOT a fabricated result: bar is null, rounds are [],
best_total is null. Re-running the ladder fresh would be wrong here:
phase_practice2 ends by OVERWRITING shell_v2.py with the best ladder
shell, so arms C/D/E would face a different body than the one Arm B
already played with - breaking the B-vs-C comparison the whole life
exists to measure. The seed keeps every arm on Life 12's one shell.

The arms skip needs NO new patch: phase_arms as shipped already loads
arms.json and skips any arm already present ("if name in arms" for
B/C, "if 'D' not in arms", "if 'E' not in arms"). The builder ASSERTS
those guards are present in the base book, so a future book change
stops this build instead of silently replaying B.

Excluded from the restore: prompts_log.jsonl and api_calls.jsonl
(pure logs - no phase reads them) and usage_pool.json (fresh session
metering - the resumed session counts its own calls). No keys are
embedded: the data folder never had any (the watcher never downloaded
one, and the folder listing confirms it).
"""
import base64
import hashlib
import io
import json
import zipfile
from pathlib import Path

BASE = Path("/home/hatch/workspace/research/memory-migration")
DATA = BASE / "kaggle_runs" / "kaggle_run_world2_vnext12_2026-12-05" / "gemini_life_data"
EXCLUDE = {"prompts_log.jsonl", "api_calls.jsonl", "usage_pool.json"}

# ---- the carried state must be exactly the filed Life 12 state ----
_checks = json.loads((DATA / "checks.json").read_text())
assert _checks.get("ablation", {}).get("valid") is True, "Life 12's ablation is not valid - do not carry it"
assert _checks.get("migration") == "PASS", _checks.get("migration")
_checks2 = json.loads((DATA / "checks2.json").read_text())
_p2 = _checks2.get("probe2", {})
assert _p2.get("finished") is True and _p2.get("passed") is True, _p2
assert len(_p2.get("history", [])) == 1 and _p2.get("best_score") == 74, _p2
_arms = json.loads((DATA / "arms.json").read_text())
assert set(_arms) == {"B"}, f"arms.json should carry B only, found {sorted(_arms)}"
assert len(_arms["B"]) == 9 and sum(r["won"] for r in _arms["B"]) == 2, "carried Arm B is not the filed 2 of 9"
assert [r["score"] for r in _arms["B"]] == [-35, -35, -35, -35, -35, -35, -40, 77, 66], \
    "carried Arm B scores are not the filed ones"
_arm_a = json.loads((DATA / "arm_a.json").read_text())
assert [r["score"] for r in _arm_a] == [98, 95, -35], "carried Arm A is not the filed 98/95/-35"
_logs = json.loads((DATA / "learning_logs.json").read_text())
assert len(_logs) == 20, f"learning logs: {len(_logs)} episodes, expected 20"
for _lv in ("L1", "L2", "L3", "L5"):
    assert sum(1 for e in _logs if e["level"] == _lv) == 5, f"{_lv} does not have its full 5 attempts"
_mem1 = json.loads((DATA / "memory_v1.json").read_text())
assert _mem1.get("audit", {}).get("proved") == 7 and _mem1.get("audit", {}).get("guessed") == 0, \
    "Life 12's audit is not 7 proved / 0 guessed"
assert len(_mem1.get("notes", [])) == 7, "Life 12 should carry 7 notes"
assert all(str(n.get("action", "")).strip().lower().startswith("when") for n in _mem1["notes"]), \
    "not every Life 12 note carries an action line"
_mem2 = json.loads((DATA / "memory_v2.json").read_text())
assert len(_mem2.get("entries", [])) == 73, "Life 12 should carry 73 crossed entries"
assert (DATA / "practice2.json").exists() is False, \
    "practice2.json exists in Life 12's folder - the ladder DID run; do not seed a skip"
assert not (DATA / "gemini_keys.json").exists() and not (DATA / "keys.json").exists(), \
    "a keys file is present in Life 12's folder - stop"
_shell_hashes = {hashlib.sha256((DATA / f).read_bytes()).hexdigest()
                 for f in ("shell_v2.py", "shell_r2_best.py", "shell_r2_try1.py")}
assert len(_shell_hashes) == 1, "Life 12's exam shell is not the probe-winning shell"

# ---- the ladder skip: seeded, done, honest (see module docstring) ----
LADDER_SKIP = {
    "bar": None,
    "rounds": [],
    "tries": 0,
    "best_gen": 0,
    "best_total": None,
    "done": True,
    "decision": ("ladder never ran in Life 12 (budget stop in Phase 5b before the V1 bar "
                 "was saved); resume keeps the probe-winning shell as the exam body so "
                 "arms C/D/E face the identical shell Arm B faced"),
    "start_tokens": 0,
    "passed_bar": None,
}

buf = io.BytesIO()
names = []
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(DATA.iterdir()):
        if p.is_file() and p.name not in EXCLUDE:
            z.write(p, f"gemini_life_data/{p.name}")
            names.append(p.name)
    z.writestr("gemini_life_data/practice2.json",
               json.dumps(LADDER_SKIP, indent=1, ensure_ascii=False))
    names.append("practice2.json (SEEDED - ladder skip, see builder docstring)")
assert "keys.json" not in names and "gemini_keys.json" not in names
assert "usage_pool.json" not in names
assert "checks.json" in names, "checks.json must be restored - it carries the valid ablation"
for need in ("memory_v1.json", "memory_v2.json", "checks.json", "checks2.json", "arm_a.json",
             "arms.json", "learning_logs.json", "shell_v2.py", "shell_r2_best.py"):
    assert need in names, f"missing state file: {need}"
b64 = base64.b64encode(buf.getvalue()).decode()
chunks = "\n".join(f'    "{b64[i:i+100]}"' for i in range(0, len(b64), 100))

restore_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": (
        "# ================= LIFE 12 RESUME DATA - embedded saved progress =================\n"
        "# This copy of the book carries Life 12's saved phase state (2026-12-05:\n"
        "# learning done - L1/L2/L3/L5, 5 attempts each under Step 1, no cut;\n"
        "# memory crossed - 73 entries (7 notes + 66 facts), audit 7/7 PROVED;\n"
        "# Step 3 whole - all 7 notes carry an action line, all 7 crossed word\n"
        "# for word; Arm A 2/3 (98/95/-35); migration PASS; probe PASSED on try 1\n"
        "# (best 74, Q gate passed); ablation VALID; Arm B PLAYED 2 of 9 and its\n"
        "# scores are carried in arms.json). It is written as lineage.zip and\n"
        "# extracted NOW, before Setup, so every finished phase is skipped by\n"
        "# its own checks and ONLY the missing exam plays run: arms C, D and E\n"
        "# (Phase 6), then the check plays (Phase 6g). Arm B is NOT replayed -\n"
        "# phase_arms skips any arm already present in arms.json. Arm C's 3\n"
        "# partial L1 plays were never saved (the budget cut it mid-arm), so C\n"
        "# replays its full 9. checks.json IS restored: it carries Life 12's\n"
        "# valid ablation, and phase_arms runs the ablation only when none is\n"
        "# on file. usage_pool.json is NOT restored: this session meters its\n"
        "# own calls.\n"
        "# THE LADDER: Life 12's practice2.json does not exist - the ladder\n"
        "# never ran (budget stop in Phase 5b before the V1 bar was saved).\n"
        "# The zip seeds a practice2.json marked done with that stated plainly\n"
        "# in its decision field (bar null, rounds empty - nothing fabricated).\n"
        "# Skipping it is deliberate: the ladder ends by overwriting shell_v2.py,\n"
        "# and C/D/E must face the IDENTICAL probe-winning shell Arm B played\n"
        "# with, or the B-vs-C comparison breaks.\n"
        "import base64, zipfile\n"
        "from pathlib import Path\n"
        "_b64 = (\n"
        f"{chunks}\n"
        ")\n"
        'Path("lineage.zip").write_bytes(base64.b64decode("".join(_b64)))\n'
        'with zipfile.ZipFile("lineage.zip") as _z:\n'
        '    _z.extractall(".")\n'
        '_done = sorted(p.name for p in Path("gemini_life_data").glob("*") if p.is_file())\n'
        'print(f"LIFE 12 RESUME DATA restored - {len(_done)} saved files in gemini_life_data.")\n'
        'print("Finished phases will be skipped; only arms C, D, E and the check plays run. Arm B is carried, not replayed.")\n'
        "# Pre-seed the exam shell with Life 12's best ladder shell. Life 12's own\n"
        "# shell_v2.py (the shell Arm B already played with) is restored with the\n"
        "# state, so this only fires if that file were ever missing: with a shell\n"
        "# in place from the start, the exam runs in EVERY path - a probe win or\n"
        "# the phase's own fallback overwrites it; a budget cut leaves it standing.\n"
        "_best = Path(\"gemini_life_data/shell_r2_best.py\")\n"
        "_seed = Path(\"gemini_life_data/shell_v2.py\")\n"
        "if _best.exists() and not _seed.exists():\n"
        "    _seed.write_text(_best.read_text())\n"
        '    print("Exam shell pre-seeded from Life 12\'s best ladder shell - the exam runs no matter what.")'
    ),
}

nb = json.loads((BASE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb").read_text())

# ---- the arms/ablation skip guards must exist in the shipped phase_arms ----
_book_text = "\n".join(c["source"] if isinstance(c["source"], str) else "".join(c["source"])
                       for c in nb["cells"])
for guard in ('if "ablation" not in checks:', "if name in arms:",
              'if "D" not in arms:', 'if "E" not in arms:'):
    assert guard in _book_text, f"phase_arms skip guard missing from the base book: {guard}"

setup_idx = next(i for i, c in enumerate(nb["cells"])
                 if "SETUP - the Gemini mind behind the doors" in c["source"])
nb["cells"].insert(setup_idx, restore_cell)
out = BASE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_RESUME_LIFE12_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written", out.name, len(nb["cells"]), "cells,", out.stat().st_size, "bytes")
print("restored files:", len(names), "| zip bytes:", len(buf.getvalue()))
print("restored:", ", ".join(names))
