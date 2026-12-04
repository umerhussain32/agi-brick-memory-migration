"""Notebook test rig for AGI_Brick_Life_GEMINI_IMPROVED_on_Kaggle.ipynb.

Copies the built notebook into a temp dir, swaps the placeholder keys for
fakes, no-ops the pip cell, injects an oracle transport (the FakeMind
from test_stub_run.py) right after the Setup cell, and executes the whole
book top to bottom with NotebookClient. Asserts the improved life
completes end to end: L5 learning, the note audit, the round-2 shell
phase, the practice ladder, the exam, the check plays, the round-2
summary record, and a keys-free export.

PLUMBING PROOF ONLY - an oracle life is never a result.
Run: groq_life/.venv/bin/python test_gemini_improved_notebook.py
"""
import json, os, sys, tempfile
from pathlib import Path

os.environ["AGI_BRICK_MIN_INTERVAL"] = "0"
HERE = Path(__file__).parent
TEST = Path(tempfile.mkdtemp(prefix="gemini_imp_nb_test_"))

import nbformat
from nbclient import NotebookClient

nb = nbformat.read(HERE / "AGI_Brick_Life_GEMINI_IMPROVED_on_Kaggle.ipynb", as_version=4)

ORACLE = '''# ================= TEST ONLY - oracle transport =================
import gemini_pool as _gp
_gp.GEMINI_CALL_CAP = 100000
from test_stub_run import FakeMind
_fake = FakeMind(Path("."))
_decides = {"n": 0}
def _oracle_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
    if tag in ("step", "step2"):
        text = _fake.model_fn(prompt, max_new_tokens=max_tokens, temperature=temperature, tag=tag)
    elif tag == "practice":
        if "Reply with exactly one word" in prompt:
            _decides["n"] += 1
            text = "REDESIGN" if _decides["n"] == 1 else "EXAM"
        else:
            text = "Plan: keep the working parts, move with a visited map, take the shield before fire."
    else:
        text = _fake.ask(prompt, tag=tag, max_tokens=max_tokens, temperature=temperature)
    return text, len(prompt) // 4, max(1, len(text) // 4)
pool.transport = _oracle_transport
print("oracle transport injected (test only)")'''

setup_idx = None
for i, c in enumerate(nb.cells):
    if c.cell_type != "code":
        continue
    s = c.source
    if "PUT-GEMINI-KEY" in s:
        c.source = s.replace('"PUT-GEMINI-KEY-1-HERE"', '"fake-gemini-1"') \
                    .replace('"PUT-GEMINI-KEY-2-HERE"', '"fake-gemini-2"')
        print(f"keys cell {i}: placeholders swapped for fakes")
    if "pip install" in s and not s.startswith("%%writefile"):
        c.source = "# pip install disabled in the notebook test"
        print(f"pip cell {i}: no-oped")
    if "Setup done" in s:
        setup_idx = i
assert setup_idx is not None, "Setup cell not found"
nb.cells.insert(setup_idx + 1, nbformat.v4.new_code_cell(ORACLE))
print(f"oracle cell injected after Setup (cell {setup_idx})")

TEST.mkdir(parents=True, exist_ok=True)
client = NotebookClient(nb, timeout=1800, kernel_name="venv-test",
                        resources={"metadata": {"path": str(TEST)}})
client.execute()
print("notebook executed with no cell errors")

errors = []
for i, c in enumerate(nb.cells):
    for o in c.get("outputs", []):
        if o.get("output_type") == "error":
            errors.append((i, o.get("ename"), o.get("evalue")))
assert not errors, f"cell errors: {errors}"

data = TEST / "gemini_life_data"
summary_path = data / "run_summary.json"
assert summary_path.exists(), "run_summary.json missing - the life did not finish"
summary = json.loads(summary_path.read_text())
assert summary["memory_crossed"] is True, summary
assert summary["arms"]["A"]["wins"] == 3, summary["arms"]
assert summary["arms"]["B"]["wins"] == 3, summary["arms"]
assert summary["ablation"]["valid"] is True, summary["ablation"]

# the improvement record: L5 was learned, the audit ran, round 2 recorded
logs = json.loads((data / "learning_logs.json").read_text())
assert any(e["level"] == "L5" for e in logs), "L5 missing from learning logs"
mem1 = json.loads((data / "memory_v1.json").read_text())
assert "audit" in mem1, "note audit missing from memory_v1.json"
r2 = summary.get("improvement_round2")
assert r2 is not None, "improvement_round2 record missing from run_summary.json"
assert r2.get("ladder_bar_v1_total") is not None, r2
checks = json.loads((data / "arms_check.json").read_text())
assert len(checks.get("rounds", [])) == 2, "check plays did not complete 2 rounds"
assert len(r2.get("check_plays") or []) == 2, r2

log = (data / "api_calls.jsonl").read_text()
assert "fake-gemini" not in log, "a key value leaked into the call log!"
zip_path = TEST / "lineage.zip"
assert zip_path.exists(), "lineage.zip missing - EXPORT cell did not run"
import zipfile
names = zipfile.ZipFile(zip_path).namelist()
assert "gemini_keys.json" not in names and "keys.json" not in names
assert any(n.endswith("improve2.py") for n in names), "improve2.py missing from export"
print("GEMINI IMPROVED NOTEBOOK TEST PASSED - full improved life executed in the "
      "notebook (L5, audit, round-2 shell, ladder, exam, check plays), summary "
      "written, export zipped, no keys in log or zip")
print("NOTE: oracle transport = plumbing proof only, never a real result.")
