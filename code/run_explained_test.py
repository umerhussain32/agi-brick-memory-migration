"""Headless end-to-end test of the EXPLAINED notebook with the stub oracle.
Plumbing proof only - stub scores are never a real result."""
import json
import os
import re
import shutil
from pathlib import Path

os.environ["AGI_BRICK_MIN_INTERVAL"] = "0"
HERE = Path(__file__).parent
TEST = HERE / "explained_test"
if TEST.exists():
    shutil.rmtree(TEST)
TEST.mkdir()

nb = json.loads((HERE / "AGI_Brick_Life_PHASES_EXPLAINED.ipynb").read_text())


def src_of(c):
    s = c["source"]
    return s if isinstance(s, str) else "".join(s)


INJECT = """# TEST ONLY - swap the real pool for the oracle transport pool
from mind_pool import PoolMind
from test_pool_run import FAKE_DOORS
from test_stub_run import FakeMind
_fake = FakeMind(OUT)
def _oracle_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
    if tag in ("step", "step2"):
        text = _fake.model_fn(prompt, max_new_tokens=max_tokens, temperature=temperature, tag=tag)
    else:
        text = _fake.ask(prompt, tag=tag, max_tokens=max_tokens, temperature=temperature)
    return text, len(prompt) // 4, max(1, len(text) // 4)
pool = PoolMind(OUT, transport=_oracle_transport, doors=FAKE_DOORS)
ab.GroqMind = lambda o: pool
mind = pool
print("TEST pool injected")"""

out_cells = []
for c in nb["cells"]:
    s = src_of(c)
    if c["cell_type"] == "code" and s.startswith("# PASTE YOUR 6 GROQ KEYS"):
        c = dict(c)
        c["source"] = re.sub(r"GROQ_KEYS = \[.*?\]",
                             'GROQ_KEYS = [\n    "gsk_dummy1",\n    "gsk_dummy2",\n]',
                             s, flags=re.S)
        out_cells.append(c)
        continue
    if c["cell_type"] == "code" and "pip install" in s and not s.startswith("%%writefile"):
        c = dict(c)
        c["source"] = 'print("install skipped in test")'
        out_cells.append(c)
        continue
    out_cells.append(c)
    if c["cell_type"] == "code" and s.startswith("# ================= SETUP"):
        inj = dict(c)
        inj["source"] = INJECT
        inj["outputs"] = []
        inj["execution_count"] = None
        out_cells.append(inj)

nb["cells"] = out_cells
nb["metadata"]["kernelspec"] = {"display_name": "venv-test", "language": "python", "name": "venv-test"}
test_nb = TEST / "explained_test.ipynb"
test_nb.write_text(json.dumps(nb, indent=1, ensure_ascii=False))

import nbformat
from nbclient import NotebookClient

nb_node = nbformat.read(test_nb, as_version=4)
client = NotebookClient(nb_node, timeout=1800, kernel_name="venv-test",
                        resources={"metadata": {"path": str(TEST)}})
client.execute()
nbformat.write(nb_node, test_nb)
nb = json.loads(test_nb.read_text())
print("EXECUTION CLEAN - no cell errors")

# verify the artifacts
data = TEST / "agi_brick_pool_data"
summary = json.loads((data / "run_summary.json").read_text())
print("memory_crossed:", summary["memory_crossed"], "| migration:", summary["migration"])
print("ablation valid:", summary["ablation"]["valid"], "| probe passed:", summary["probe"]["passed"])
for arm in ("A", "B", "C", "D"):
    print(f"arm {arm} wins (stub):", summary["arms"][arm]["wins"])
arms = json.loads((data / "arms.json").read_text())
want_keys = {"level", "won", "died", "score", "steps", "pickups", "crash"}
for arm in ("B", "C", "D"):
    assert len(arms[arm]) == 3 and all(set(r) == want_keys for r in arms[arm]), arm
print("arms.json shape: OK (3 levels x exact keys for B, C, D)")

# the opened Phase 6 cells really ran (their own prints, not phase_arms')
all_out = ""
for c in nb["cells"]:
    for o in c.get("outputs", []):
        all_out += o.get("text", "")
for needle in ("Arm B wins", "Arm C wins", "Arm D wins", "Ablation:", "TEST pool injected"):
    assert needle in all_out, f"missing output: {needle}"
print("opened-cell outputs: OK (6a-6f prints present)")

# code files byte-identical to the winning run's copies
import filecmp
for f in ("gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
          "agi_brick_groq.py", "run_api_life.py", "test_stub_run.py", "test_pool_run.py"):
    assert filecmp.cmp(TEST / f, HERE / "groq_life" / f, shallow=False), f
print("8 code files byte-identical: OK")
print("ALL CHECKS PASSED")
