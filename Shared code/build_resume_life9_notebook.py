"""Builds the Life 9 RESUME copy of the Gemini VNext2 book.

The original book is untouched. The copy adds ONE cell, immediately
before the Setup cell: it carries Life 9's saved phase state (from the
filed run of 2026-12-02) as an embedded zip, writes it as lineage.zip
and extracts it - so every finished phase (learning, notes, audit,
Arm A, migration, probe, ladder) is skipped by its own file checks
and ONLY the missing exam runs: Phase 6 (ablation + arms B/C/D/E) and
Phase 6g (check plays). Life 9 stopped cleanly after the ladder when
the day budget ended; B/C/D/E never played.

Excluded from the restore: prompts_log.jsonl and api_calls.jsonl
(pure logs - no phase reads them), usage_pool.json (fresh session
metering - the resumed session counts its own calls), and
checks.json - phase_arms skips the ablation if one is on file, so
keeping Life 9's partial checks would block a fresh ablation in the
resumed exam; the probe state lives in checks2.json. No keys are
embedded: the data folder never had any.
"""
import base64
import io
import json
import zipfile
from pathlib import Path

BASE = Path("/home/hatch/workspace/research/memory-migration")
DATA = BASE / "kaggle_runs" / "kaggle_run_world2_vnext9_2026-12-02" / "gemini_life_data"
EXCLUDE = {"prompts_log.jsonl", "api_calls.jsonl", "checks.json", "usage_pool.json"}

buf = io.BytesIO()
names = []
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(DATA.iterdir()):
        if p.is_file() and p.name not in EXCLUDE:
            z.write(p, f"gemini_life_data/{p.name}")
            names.append(p.name)
assert "keys.json" not in names and "gemini_keys.json" not in names
assert "checks.json" not in names and "usage_pool.json" not in names
for need in ("memory_v1.json", "memory_v2.json", "checks2.json", "arm_a.json",
             "practice2.json", "shell_v2.py", "shell_r2_best.py", "learning_logs.json"):
    assert need in names, f"missing state file: {need}"
b64 = base64.b64encode(buf.getvalue()).decode()
chunks = "\n".join(f'    "{b64[i:i+100]}"' for i in range(0, len(b64), 100))

restore_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": (
        "# ================= LIFE 9 RESUME DATA - embedded saved progress =================\n"
        "# This copy of the book carries Life 9's saved phase state (2026-12-02:\n"
        "# learning done L1/L2/L3/L5, memory crossed - 20 entries, audit 7/7 PROVED,\n"
        "# Arm A 2/3, migration PASS, probe PASSED on try 3, ladder done). It is\n"
        "# written as lineage.zip and extracted NOW, before Setup, so every finished\n"
        "# phase is skipped by its own checks and ONLY the missing exam runs\n"
        "# (Phase 6 ablation + arms B/C/D/E, then the check plays).\n"
        "# checks.json is NOT restored: phase_arms skips the ablation if one is on\n"
        "# file, so the resumed exam must record a fresh one. usage_pool.json is NOT\n"
        "# restored either: this session meters its own calls.\n"
        "import base64, zipfile\n"
        "from pathlib import Path\n"
        "_b64 = (\n"
        f"{chunks}\n"
        ")\n"
        'Path("lineage.zip").write_bytes(base64.b64decode("".join(_b64)))\n'
        'with zipfile.ZipFile("lineage.zip") as _z:\n'
        '    _z.extractall(".")\n'
        '_done = sorted(p.name for p in Path("gemini_life_data").glob("*") if p.is_file())\n'
        'print(f"LIFE 9 RESUME DATA restored - {len(_done)} saved files in gemini_life_data.")\n'
        'print("Finished phases will be skipped; only the missing exam (Phase 6 + check plays) runs.")\n'
        "# Pre-seed the exam shell with Life 9's best probe shell. Life 9's own\n"
        "# shell_v2.py (the ladder's best generation, probe-confirmed) is restored\n"
        "# with the state, so this only fires if that file were ever missing: with\n"
        "# a shell in place from the start, the exam runs in EVERY path - a probe\n"
        "# win or the phase's own fallback overwrites it; a budget cut leaves it\n"
        "# standing.\n"
        "_best = Path(\"gemini_life_data/shell_r2_best.py\")\n"
        "_seed = Path(\"gemini_life_data/shell_v2.py\")\n"
        "if _best.exists() and not _seed.exists():\n"
        "    _seed.write_text(_best.read_text())\n"
        '    print("Exam shell pre-seeded from Life 9\'s best probe shell - the exam runs no matter what.")'
    ),
}

nb = json.loads((BASE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb").read_text())
setup_idx = next(i for i, c in enumerate(nb["cells"])
                 if "SETUP - the Gemini mind behind the doors" in c["source"])
nb["cells"].insert(setup_idx, restore_cell)
out = BASE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_RESUME_LIFE9_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written", out.name, len(nb["cells"]), "cells,", out.stat().st_size, "bytes")
print("restored files:", len(names), "| zip bytes:", len(buf.getvalue()))
print("restored:", ", ".join(names))
