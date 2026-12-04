"""Headless end-to-end test of the IMPROVED notebook with the stub oracle.
Plumbing proof only - stub scores are never a real result."""
import json
import os
import re
import shutil
from pathlib import Path

os.environ["AGI_BRICK_MIN_INTERVAL"] = "0"
HERE = Path(__file__).parent
TEST = HERE / "improve_test"
if TEST.exists():
    shutil.rmtree(TEST)
TEST.mkdir()

nb = json.loads((HERE / "AGI_Brick_Life_IMPROVED_on_Kaggle.ipynb").read_text())


def src_of(c):
    s = c["source"]
    return s if isinstance(s, str) else "".join(s)


INJECT = """# TEST ONLY - swap the real pool for the oracle transport pool
import re
from mind_pool import PoolMind
from test_pool_run import FAKE_DOORS
from test_stub_run import FakeMind

class ImproveFakeMind(FakeMind):
    def __init__(self, out):
        super().__init__(out)
        self.decisions = 0
    def ask(self, prompt, tag="step", max_tokens=160, temperature=0.1):
        if tag == "practice":
            if "REDESIGN or EXAM" in prompt:
                self.decisions += 1
                if self.decisions == 1:
                    return "REDESIGN\\nI want one better body first."
                return "EXAM\\nMy best body is ready."
            return ("Plan in words:\\n- My bodies were slow and walked in circles.\\n"
                    "- The new body must keep a visited record and head for the exit.\\n"
                    "- It must show its memory whole, with evidence.")
        if tag == "notes" and "judge it yourself" in prompt:
            ids = re.findall(r'"id": "(n\\d+)"', prompt)
            proof = ""
            for line in prompt.split("\\n"):
                if " did " in line and " -> " in line:
                    proof = line.strip()
                    break
            marks = [{"id": i, "mark": "PROVED", "proof": proof}
                     for i in dict.fromkeys(ids)]
            return json.dumps(marks)
        return super().ask(prompt, tag=tag, max_tokens=max_tokens, temperature=temperature)

_fake = ImproveFakeMind(OUT)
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
test_nb = TEST / "improve_test.ipynb"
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

# ---- verify the base artifacts (same as the explained test)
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
print("arms.json shape: OK")

# ---- verify the improvement artifacts
learn_levels = {e["level"] for e in json.loads((data / "learning_logs.json").read_text())}
assert "L5" in learn_levels, f"L5 missing from learning: {learn_levels}"
print("learning levels:", sorted(learn_levels))
assert {e["level"] for e in summary["learning"]} == learn_levels, "summary learning list not patched"
print("summary learning list covers L5: OK")

mem_v1 = json.loads((data / "memory_v1.json").read_text())
assert mem_v1.get("audit", {}).get("marked", 0) == len(mem_v1["notes"]), mem_v1.get("audit")
assert all("mark" in n for n in mem_v1["notes"]), "not every note carries a mark"
print("audit:", mem_v1["audit"], "- every note marked: OK")

practice = json.loads((data / "practice.json").read_text())
assert practice["bar"] is not None and practice["done"], "practice not finished"
assert len(practice["rounds"]) >= 2, f"expected >=2 generations, got {len(practice['rounds'])}"
assert practice["decision"] == "the mind chose EXAM", practice["decision"]
best_src = (data / "shell_v2.py").read_text()
assert best_src == (data / f"shell_gen{practice['best_gen']}.py").read_text(), "exam shell is not the practice best"
print(f"practice: bar {practice['bar']['total']} | rounds "
      f"{[(r['gen'], r['total']) for r in practice['rounds']]} | best gen {practice['best_gen']} "
      f"| passed_bar {practice['passed_bar']} | decision: {practice['decision']}")

checks = json.loads((data / "arms_check.json").read_text())
assert len(checks["rounds"]) == 2, "check plays must have 2 rounds"
for rnd in checks["rounds"]:
    for arm in ("B", "C", "D"):
        assert len(rnd[arm]) == 3 and all(set(r) == want_keys for r in rnd[arm]), (arm, rnd)
print("arms_check.json: 2 rounds x B/C/D x 3 levels: OK")

imp_rec = summary.get("improvement") or {}
assert imp_rec.get("practice_bar_v1_total") == practice["bar"]["total"], "summary improvement record mismatch"
assert len(imp_rec.get("check_plays", [])) == 2, "summary check plays missing"
print("run_summary improvement record: OK")

# opened/new cell outputs present
all_out = ""
for c in nb["cells"]:
    for o in c.get("outputs", []):
        t = o.get("text", "")
        all_out += "".join(t) if isinstance(t, list) else t
for needle in ("Phase 2b done", "Phase 5b done", "Phase 6g done", "TEST pool injected",
               "Improvement file loaded"):
    assert needle in all_out, f"missing output: {needle}"
print("new-cell outputs: OK (2b, 5b, 6g prints present)")

# code files byte-identical to groq_life (all 9 now)
import filecmp
for f in ("gridworld.py", "agents.py", "memory_agent.py", "mind_pool.py",
          "agi_brick_groq.py", "run_api_life.py", "test_stub_run.py", "test_pool_run.py",
          "improve.py"):
    assert filecmp.cmp(TEST / f, HERE / "groq_life" / f, shallow=False), f
print("9 code files byte-identical: OK")
print("ALL CHECKS PASSED")
