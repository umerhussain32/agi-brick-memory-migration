"""Builds the Life 10 RESUME copy of the Gemini VNext2 book.

The original book is untouched. The copy adds ONE cell, immediately
before the Setup cell: it carries Life 10's saved phase state (from the
filed run of 2026-12-03) as an embedded zip, writes it as lineage.zip
and extracts it - so every finished phase (learning, notes, audit,
Arm A, migration, probe, ladder, ablation, Arm B) is skipped by its own
file checks and ONLY the missing exam plays run: arms C, D and E in
Phase 6, then the check plays (Phase 6g). Life 10 stopped cleanly after
Arm B when the day budget ended; C/D/E never played. Arm B's scores are
CARRIED in the restored arms.json, never replayed; the summary then
computes B_beats_C from carried B (3 of 9) against the new C.

checks.json IS restored this time (Life 9's was not): Life 10's
checks.json carries a genuinely run, VALID ablation
({"ran": true, "valid": true, "score": -40}) against Life 10's own
shell. phase_arms runs the ablation only if "ablation" is not in
checks, and Phase 6 loads checks from checks.json - so restoring it
carries the valid ablation and saves the calls. No wrong skip follows:
the other checks consumers in the resumed path (Phase 4's migration
stamp, Phase 7's summary) load the file and merge/read those same keys,
and phase_shell2 never reaches its checks.json "probe" branch because
probe2 state exists and is finished.

The arms skip needs NO new patch: phase_arms as shipped already loads
arms.json and skips any arm already present ("if name in arms" for
B/C, "if 'D' not in arms", "if 'E' not in arms"). The builder ASSERTS
those guards are present in the base book, so a future book change
stops this build instead of silently replaying B.

Excluded from the restore: prompts_log.jsonl and api_calls.jsonl
(pure logs - no phase reads them) and usage_pool.json (fresh session
metering - the resumed session counts its own calls). No keys are
embedded: the data folder never had any (the watcher deleted the
downloaded gemini_keys.json unopened).
"""
import base64
import io
import json
import zipfile
from pathlib import Path

BASE = Path("/home/hatch/workspace/research/memory-migration")
DATA = BASE / "kaggle_runs" / "kaggle_run_world2_vnext10_2026-12-03" / "gemini_life_data"
EXCLUDE = {"prompts_log.jsonl", "api_calls.jsonl", "usage_pool.json"}

# ---- the carried state must be exactly the filed Life 10 state ----
_checks = json.loads((DATA / "checks.json").read_text())
assert _checks.get("ablation", {}).get("valid") is True, "Life 10's ablation is not valid - do not carry it"
assert _checks.get("migration") == "PASS", _checks.get("migration")
_arms = json.loads((DATA / "arms.json").read_text())
assert set(_arms) == {"B"}, f"arms.json should carry B only, found {sorted(_arms)}"
assert len(_arms["B"]) == 9 and sum(r["won"] for r in _arms["B"]) == 3, "carried Arm B is not the filed 3 of 9"
_arm_a = json.loads((DATA / "arm_a.json").read_text())
assert [r["score"] for r in _arm_a] == [98, 97, 72], "carried Arm A is not the filed 98/97/72"
_logs = json.loads((DATA / "learning_logs.json").read_text())
assert len(_logs) == 20, f"learning logs: {len(_logs)} episodes, expected 20"
for _lv in ("L1", "L2", "L3", "L5"):
    assert sum(1 for e in _logs if e["level"] == _lv) == 5, f"{_lv} does not have its full 5 attempts"

buf = io.BytesIO()
names = []
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(DATA.iterdir()):
        if p.is_file() and p.name not in EXCLUDE:
            z.write(p, f"gemini_life_data/{p.name}")
            names.append(p.name)
assert "keys.json" not in names and "gemini_keys.json" not in names
assert "usage_pool.json" not in names
assert "checks.json" in names, "checks.json must be restored - it carries the valid ablation"
for need in ("memory_v1.json", "memory_v2.json", "checks.json", "checks2.json", "arm_a.json",
             "arms.json", "practice2.json", "shell_v2.py", "shell_r2_best.py", "learning_logs.json"):
    assert need in names, f"missing state file: {need}"
b64 = base64.b64encode(buf.getvalue()).decode()
chunks = "\n".join(f'    "{b64[i:i+100]}"' for i in range(0, len(b64), 100))

restore_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": (
        "# ================= LIFE 10 RESUME DATA - embedded saved progress =================\n"
        "# This copy of the book carries Life 10's saved phase state (2026-12-03:\n"
        "# learning done - L1/L2/L3/L5, 5 attempts each under Step 1, no cut;\n"
        "# memory crossed - 65 entries, audit 6/6 PROVED; Arm A 3/3 (98/97/72);\n"
        "# migration PASS; probe finished in 11 tries (not passed - the ladder's\n"
        "# best shell is the exam body); ladder done; ablation VALID; Arm B PLAYED\n"
        "# 3 of 9 and its scores are carried in arms.json). It is written as\n"
        "# lineage.zip and extracted NOW, before Setup, so every finished phase is\n"
        "# skipped by its own checks and ONLY the missing exam plays run: arms\n"
        "# C, D and E (Phase 6), then the check plays (Phase 6g). Arm B is NOT\n"
        "# replayed - phase_arms skips any arm already present in arms.json.\n"
        "# checks.json IS restored: it carries Life 10's valid ablation, and\n"
        "# phase_arms runs the ablation only when none is on file. usage_pool.json\n"
        "# is NOT restored: this session meters its own calls.\n"
        "import base64, zipfile\n"
        "from pathlib import Path\n"
        "_b64 = (\n"
        f"{chunks}\n"
        ")\n"
        'Path("lineage.zip").write_bytes(base64.b64decode("".join(_b64)))\n'
        'with zipfile.ZipFile("lineage.zip") as _z:\n'
        '    _z.extractall(".")\n'
        '_done = sorted(p.name for p in Path("gemini_life_data").glob("*") if p.is_file())\n'
        'print(f"LIFE 10 RESUME DATA restored - {len(_done)} saved files in gemini_life_data.")\n'
        'print("Finished phases will be skipped; only arms C, D, E and the check plays run. Arm B is carried, not replayed.")\n'
        "# Pre-seed the exam shell with Life 10's best ladder shell. Life 10's own\n"
        "# shell_v2.py (the shell Arm B already played with) is restored with the\n"
        "# state, so this only fires if that file were ever missing: with a shell\n"
        "# in place from the start, the exam runs in EVERY path - a probe win or\n"
        "# the phase's own fallback overwrites it; a budget cut leaves it standing.\n"
        "_best = Path(\"gemini_life_data/shell_r2_best.py\")\n"
        "_seed = Path(\"gemini_life_data/shell_v2.py\")\n"
        "if _best.exists() and not _seed.exists():\n"
        "    _seed.write_text(_best.read_text())\n"
        '    print("Exam shell pre-seeded from Life 10\'s best ladder shell - the exam runs no matter what.")'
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
out = BASE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_RESUME_LIFE10_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written", out.name, len(nb["cells"]), "cells,", out.stat().st_size, "bytes")
print("restored files:", len(names), "| zip bytes:", len(buf.getvalue()))
print("restored:", ", ".join(names))
