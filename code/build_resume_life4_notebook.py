"""Builds the Life 4 RESUME copy of the Gemini VNext2 book.

The original book is untouched. The copy adds ONE cell, immediately
before the Setup cell: it carries Life 4's saved phase state (from the
filed run of 2026-11-29) as an embedded zip, writes it as lineage.zip
and extracts it - so the pool's Setup reads the restored usage, the
book's own RESUME cell re-extracts harmlessly, and every finished
phase (learning, notes, audit, Arm A, migration) is skipped by its
own file checks. Phase 5 continues the probe at try 7.

Excluded from the restore: prompts_log.jsonl and api_calls.jsonl
(pure logs - no phase reads them; the score cell's visibility then
counts the resumed session's prompts only), and checks.json - it
carries Life 4's FAILED ablation, recorded when Phase 6 tried to
start without a shell; phase_arms skips the ablation if one is on
file, so keeping it would poison the resumed run with an invalid
ablation. Dropping it costs nothing: the probe state lives in
checks2.json. No keys are embedded: the data folder never had any.
"""
import base64
import io
import json
import zipfile
from pathlib import Path

BASE = Path("/home/hatch/workspace/research/memory-migration")
DATA = BASE / "kaggle_runs" / "kaggle_run_world2_vnext4_2026-11-29" / "gemini_life_data"
EXCLUDE = {"prompts_log.jsonl", "api_calls.jsonl", "checks.json"}

buf = io.BytesIO()
names = []
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(DATA.iterdir()):
        if p.is_file() and p.name not in EXCLUDE:
            z.write(p, f"gemini_life_data/{p.name}")
            names.append(p.name)
assert "keys.json" not in names and "gemini_keys.json" not in names
b64 = base64.b64encode(buf.getvalue()).decode()
chunks = "\n".join(f'    "{b64[i:i+100]}"' for i in range(0, len(b64), 100))

restore_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": (
        "# ================= LIFE 4 RESUME DATA - embedded saved progress =================\n"
        "# This copy of the book carries Life 4's saved phase state (2026-11-29:\n"
        "# learning done, memory crossed, audit done, Arm A 3/3, migration done,\n"
        "# probe unfinished at 6 tries). It is written as lineage.zip and extracted\n"
        "# NOW, before Setup, so the pool reads the restored usage file and every\n"
        "# finished phase is skipped by its own checks. Phase 5 continues at try 7.\n"
        "# checks.json is NOT restored: it holds the failed ablation from Life 4's\n"
        "# broken exam start, and the resumed run must record a fresh one.\n"
        "import base64, zipfile\n"
        "from pathlib import Path\n"
        "_b64 = (\n"
        f"{chunks}\n"
        ")\n"
        'Path("lineage.zip").write_bytes(base64.b64decode("".join(_b64)))\n'
        'with zipfile.ZipFile("lineage.zip") as _z:\n'
        '    _z.extractall(".")\n'
        '_done = sorted(p.name for p in Path("gemini_life_data").glob("*") if p.is_file())\n'
        'print(f"LIFE 4 RESUME DATA restored - {len(_done)} saved files in gemini_life_data.")\n'
        'print("Finished phases will be skipped; the probe continues where Life 4 stopped.")\n'
        "# Pre-seed the exam shell with Life 4's best probe shell (-35). Life 4 died\n"
        "# because the probe phase was cut BEFORE any shell was saved, and every\n"
        "# later phase broke on the missing file. With the best shell in place from\n"
        "# the start, the ladder and the exam run in EVERY path: a probe win or the\n"
        "# phase's own fallback overwrites it; a budget cut leaves it standing.\n"
        "_best = Path(\"gemini_life_data/shell_r2_best.py\")\n"
        "_seed = Path(\"gemini_life_data/shell_v2.py\")\n"
        "if _best.exists() and not _seed.exists():\n"
        "    _seed.write_text(_best.read_text())\n"
        '    print("Exam shell pre-seeded from Life 4\'s best probe shell - the exam runs no matter what.")'
    ),
}

nb = json.loads((BASE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb").read_text())
setup_idx = next(i for i, c in enumerate(nb["cells"])
                 if "SETUP - the Gemini mind behind the doors" in c["source"])
nb["cells"].insert(setup_idx, restore_cell)
out = BASE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_RESUME_LIFE4_on_Kaggle.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written", out.name, len(nb["cells"]), "cells,", out.stat().st_size, "bytes")
print("restored files:", len(names), "| zip bytes:", len(buf.getvalue()))
