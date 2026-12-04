"""Headless end-to-end test of the ROUND-2 notebook with the stub oracle,
restoring the REAL round-1 state (downloaded from Kaggle) as the fixture.
Plumbing proof only - stub scores are never a real result."""
import json
import os
import re
import shutil
from pathlib import Path

os.environ["AGI_BRICK_MIN_INTERVAL"] = "0"
HERE = Path(__file__).parent
TEST = HERE / "improve2_build" / "round2_test"
if TEST.exists():
    shutil.rmtree(TEST)
TEST.mkdir(parents=True)

# ---- fixture: the real round-1 output, as an attached kernel input
FIX = HERE / "kaggle_runs" / "kaggle_run_improved_2026-11-24"
fixture_data = TEST / "kaggle_input" / "agi-brick-life-improved" / "agi_brick_pool_data"
fixture_data.mkdir(parents=True)
for f in FIX.iterdir():
    if f.is_file():
        shutil.copy2(f, fixture_data / f.name)
print("fixture staged:", len(list(fixture_data.iterdir())), "files (incl. ledgers to be skipped)")

nb = json.loads((HERE / "AGI_Brick_Life_IMPROVED_ROUND2_on_Kaggle.ipynb").read_text())


def src_of(c):
    s = c["source"]
    return s if isinstance(s, str) else "".join(s)


INJECT = """# TEST ONLY - swap the real pool for the oracle transport pool
import re
from mind_pool import PoolMind
from test_pool_run import FAKE_DOORS
from test_stub_run import FakeMind

class Round2FakeMind(FakeMind):
    def __init__(self, out):
        super().__init__(out)
        self.decisions = 0
        self.seen = []
    def ask(self, prompt, tag="step", max_tokens=160, temperature=0.1):
        self.seen.append((tag, prompt))
        if tag == "practice":
            if "REDESIGN or EXAM" in prompt:
                self.decisions += 1
                if self.decisions == 1:
                    return "REDESIGN\\nI want one better body first."
                return "EXAM\\nMy best body is ready."
            return ("Plan in words:\\n- My bodies were slow and walked in circles.\\n"
                    "- The new body must keep a visited record and head for the exit.\\n"
                    "- It must show its memory whole, with evidence.")
        return super().ask(prompt, tag=tag, max_tokens=max_tokens, temperature=temperature)

_fake = Round2FakeMind(OUT)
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
test_nb = TEST / "round2_test.ipynb"
test_nb.write_text(json.dumps(nb, indent=1, ensure_ascii=False))

import nbformat
from nbclient import NotebookClient

nb_node = nbformat.read(test_nb, as_version=4)
client = NotebookClient(nb_node, timeout=1800, kernel_name="venv-test",
                        resources={"metadata": {"path": str(TEST)}})
client.execute()
nbformat.write(nb_node, test_nb)
print("EXECUTION CLEAN - no cell errors (the score cell included)")

# ---- the RESUME cell must have restored the round-1 life, minus ledgers
executed = json.loads(test_nb.read_text())
def out_text(o):
    t = o.get("text", "")
    return "".join(t) if isinstance(t, list) else t


resume_out = ""
for c in executed["cells"]:
    s = src_of(c)
    if s.startswith("# ================= RESUME"):
        resume_out = "".join(out_text(o) for o in c.get("outputs", [])
                             if o.get("output_type") == "stream")
assert "Round-1 life restored" in resume_out, resume_out
print("RESUME:", resume_out.strip().split("\n")[0])

data = TEST / "agi_brick_pool_data"
assert (data / "practice.json").exists(), "round-1 practice state must be restored"
fixture_first_call = (fixture_data / "api_calls.jsonl").read_text().split("\n")[0]
final_first_call = (data / "api_calls.jsonl").read_text().split("\n")[0]
assert final_first_call != fixture_first_call, \
    "the fixture's api_calls.jsonl must NOT have been restored"
final_usage = json.loads((data / "usage_pool.json").read_text())
final_tokens = sum(v["tokens"] for day in final_usage.values() for v in day.values())
fixture_tokens = sum(v["tokens"] for day in
                     json.loads((fixture_data / "usage_pool.json").read_text()).values()
                     for v in day.values())
assert final_tokens < fixture_tokens // 4, \
    f"usage_pool.json looks restored ({final_tokens} vs fixture {fixture_tokens})"
print("ledger skip: OK (both ledgers are the test run's own, not the fixture's)")

# ---- round-2 artifacts
summary = json.loads((data / "run_summary.json").read_text())
print("memory_crossed:", summary["memory_crossed"], "| migration:", summary["migration"])
for arm in ("A", "B", "C", "D"):
    assert arm in summary["arms"], f"arm {arm} missing from summary"
    print(f"arm {arm} wins (stub):", summary["arms"][arm]["wins"])
assert summary.get("improvement"), "round-1 record missing"
r2 = summary.get("improvement_round2")
assert r2, "round-2 record missing"
print("round2 record:", {k: r2[k] for k in ("probe2_passed", "probe2_tries",
      "ladder_bar_v1_total", "ladder_best_total", "ladder_passed_bar")})
assert r2["probe2_passed"] is True
assert r2["probe2_final"] and r2["probe2_final"]["won"] is True
checks2 = json.loads((data / "checks2.json").read_text())
assert checks2["probe2"]["passed"] is True
practice2 = json.loads((data / "practice2.json").read_text())
assert practice2["done"] is True and len(practice2["rounds"]) >= 2

# phase prints prove the flow ran (prompt contents were proven in the unit test)
all_out = ""
for c in executed["cells"]:
    for o in c.get("outputs", []):
        if o.get("output_type") == "stream":
            all_out += out_text(o)
assert "[shell2] PROBE WON" in all_out
assert "[practice2] generation 2" in all_out
assert "final probe re-take" in all_out
print("phase prints: shell2 win, ladder generation 2, final probe re-take - all present")

# ---- EXPORT
import zipfile
z = zipfile.ZipFile(TEST / "lineage.zip")
names = z.namelist()
assert "keys.json" not in names
assert "improve2.py" in names and "checks2.json" in " ".join(names)
print("EXPORT: lineage.zip OK - improve2.py inside, keys.json NOT inside")
print("ALL ROUND-2 NOTEBOOK CHECKS PASSED")
