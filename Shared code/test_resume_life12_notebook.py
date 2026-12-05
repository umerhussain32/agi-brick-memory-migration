"""Notebook test rig (World 2 VNext) for AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_RESUME_LIFE12_on_Kaggle.ipynb.

Copies the built notebook into a temp dir, swaps the placeholder keys for
fakes, no-ops the pip cell, injects an oracle transport (the FakeMind
from test_stub_run.py) right after the Setup cell, and executes the whole
book top to bottom with NotebookClient. Asserts the RESUMED life completes end to end: Life 12's saved state
is restored and carried (learning 20 episodes under Step 1, notes, audit
7/7 PROVED, Step 3 action lines 7/7 written and 7/7 crossed, Arm A 2/3
98/95/-35, probe PASSED on try 1 (best 74), ablation VALID, Arm B 2/9 -
none of it redone), the practice ladder is SKIPPED by the seeded done
state (it never ran in Life 12 - the probe-winning shell stays the exam
body for every arm), and ONLY the missing exam plays run: arms C, D and
E, the check plays, the round-2 summary record, and a keys-free export.
The final B_beats_C must be computed from the CARRIED B (2 wins) against
the rig-played C.

PLUMBING PROOF ONLY - an oracle life is never a result.
Run: groq_life/.venv/bin/python test_resume_life12_notebook.py
"""
import json, os, sys, tempfile
from pathlib import Path

os.environ["AGI_BRICK_MIN_INTERVAL"] = "0"
HERE = Path(__file__).parent
TEST = Path(tempfile.mkdtemp(prefix="gemini_imp_nb_test_"))

import nbformat
from nbclient import NotebookClient

nb = nbformat.read(HERE / "AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_RESUME_LIFE12_on_Kaggle.ipynb", as_version=4)

ORACLE = '''# ================= TEST ONLY - oracle transport =================
import gemini_pool as _gp
_gp.GEMINI_CALL_CAP = 100000
from test_stub_run import FakeMind
_fake = FakeMind(Path("."))
_decides = {"n": 0}
def _oracle_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
    if tag.startswith("step"):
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
assert summary["arms"]["A"]["wins"] == 2, summary["arms"]  # carried from Life 12, not replayed
# Arm B is CARRIED from Life 12's own run - its exact filed scores, not
# rig plays. Arms C and E play through Life 12's own shell under the
# FakeMind oracle; D plays through the reference shell. (Known FakeMind
# limit, proven in Life 9's rig: if the shell's step prompts carry no
# grid, the planner cannot drive it and its plays record as step-0
# crashes - a stub limit, not a book fault. The machinery proof is that
# every arm is PLAYED for its full count, D wins under the same oracle,
# and the ablation stayed valid.)
assert summary["arms"]["B"]["scores"] == [-35, -35, -35, -35, -35, -35, -40, 77, 66], summary["arms"]
assert summary["arms"]["B"]["wins"] == 2, summary["arms"]
assert len(summary["arms"]["C"]["scores"]) == 9, summary["arms"]
assert len(summary["arms"]["E"]["scores"]) == 3, summary["arms"]
assert summary["arms"]["D"]["wins"] == 3, summary["arms"]
# the ablation is Life 12's own VALID one, carried in checks.json - not re-run
assert summary["ablation"] == {"ran": True, "valid": True, "score": -40}, summary["ablation"]
# B_beats_C compares the carried B (2 wins) against the C the rig just played
assert summary["B_beats_C"] == (summary["arms"]["B"]["wins"] > summary["arms"]["C"]["wins"]), summary
assert summary["exam_repeats_bc"] == 3, summary
assert summary["arm_a_cut"] is False and summary["learning_cut"] is False, summary

# the improvement record: L5 was learned (5 attempts - Step 1), the audit ran, round 2 recorded
logs = json.loads((data / "learning_logs.json").read_text())
assert any(e["level"] == "L5" for e in logs), "L5 missing from learning logs"
_learn_sum = {e["level"]: e["attempts"] for e in summary["learning"]}
assert _learn_sum == {"L1": 5, "L2": 5, "L3": 5, "L5": 5}, _learn_sum
mem1 = json.loads((data / "memory_v1.json").read_text())
assert "audit" in mem1, "note audit missing from memory_v1.json"
r2 = summary.get("improvement_round2")
assert r2 is not None, "improvement_round2 record missing from run_summary.json"
assert r2.get("probe2_passed") is True and r2.get("probe2_tries") == 1, r2
# the ladder never ran in Life 12 - the resume seeds a done state, so the
# summary must show the skip, not a played ladder
assert r2.get("ladder_bar_v1_total") is None, r2
assert r2.get("ladder_best_total") is None, r2
assert "ladder never ran in Life 12" in (r2.get("ladder_decision") or ""), r2
checks = json.loads((data / "arms_check.json").read_text())
assert len(checks.get("rounds", [])) == 2, "check plays did not complete 2 rounds"
assert len(r2.get("check_plays") or []) == 2, r2

# World 2 regime: teaching in learning (full logs), and the world module
# itself verified directly - arm result files keep no step logs, so the
# silence is proven on the written gridworld.py from this very run.
learn_fb = [e["feedback"] for ep in logs for e in ep["log"]]
assert any("warm-proof" in fb for fb in learn_fb), \
    "the world's own teaching feedback missing in learning"
assert not any("strong heat" in fb for fb in learn_fb), \
    "a sign leaked into learning"
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("gw2_rig", TEST / "gridworld.py")
gw2 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(gw2)
assert gw2._silence("Your shield orb absorbs the ember heat. You are safe.") == "You move."
assert gw2._silence("You picked up the r key.") == "You picked up something."
assert gw2._silence("You picked up a shield orb. It feels warm-proof.") == "You picked up something."
assert gw2._silence("The ember floor burns you. You die.") == "The play ends."
assert gw2._silence("The r key opens the R door.") == "Something opens."
assert gw2._silence("The exit is sealed by a gem-shaped lock.") == "It will not open."
_env = gw2.GridWorld("L2")
_ember = next((x, y) for y, row in enumerate(_env.static)
              for x, ch in enumerate(row) if ch == "~")
_env.pos = (_ember[0], _ember[1] + 1)   # stand next to the embers
gw2.set_feedback_mode("teaching")
assert "strong heat" not in _env.observe()["feedback"], "a sign leaked into teaching mode"
gw2.set_feedback_mode("silent")
assert "strong heat" not in _env.observe()["feedback"], "a sign leaked into silent mode"
gw2.set_feedback_mode("teaching")
print("World 2 regime verified: learning is the world's own feedback, the exam is silent")

log = (data / "api_calls.jsonl").read_text()
assert "fake-gemini" not in log, "a key value leaked into the call log!"
zip_path = TEST / "lineage.zip"
assert zip_path.exists(), "lineage.zip missing - EXPORT cell did not run"
import zipfile
names = zipfile.ZipFile(zip_path).namelist()
assert "gemini_keys.json" not in names and "keys.json" not in names
assert any(n.endswith("improve2.py") for n in names), "improve2.py missing from export"
# ---- VNext asserts: clock, label, L5, Arm E ----
assert summary["model"] == "gemini-3.5-flash-lite", summary["model"]
_levels = {l["level"] for l in summary["learning"]}
assert "L5" in _levels, _levels
assert "E" in summary["arms"], list(summary["arms"])
assert "ARM_STEPS = 40" in (TEST / "agi_brick_groq.py").read_text()
assert "q_gate" in (TEST / "improve2.py").read_text()
print("VNext2 asserts OK: clock 40, true model label, L5 in the summary, Arm E played")

# ---- unit test: the harder audit + Gate 2 (fabricated minds) ----
import copy as _copy, tempfile as _tf
sys.path.insert(0, str(TEST))
import agi_brick_groq as ab_t
import improve as imp_t
from agents import PlannerAgent as _PA
from gridworld import RULESET as _RS
_ep = ab_t.run_episode("L1", _PA(_RS), 120)
_ep["attempt"] = 1
_record = ab_t.life_record([_ep])
_lines = [l.strip() for l in _record.split("\n") if len(l.strip()) > 10]
_proof = next((l for l in _lines if "opens the" in l), _lines[0])
_against = next((l for l in _lines if l != _proof and "picked up" in l), _lines[-1])


class _FM:
    def __init__(self, reply):
        self.reply = reply

    def ask(self, prompt, tag=None, max_tokens=None, temperature=None):
        return self.reply


_mem = {"notes": [{"id": "n1", "rule": "r1", "evidence_quote": "q1"},
                  {"id": "n2", "rule": "r2", "evidence_quote": "q2"}],
        "store": {"facts": []}}
_reply1 = json.dumps([
    {"id": "n1", "claim": "If x, then y", "proof": _proof, "against": "",
     "falsifier": "f1", "closest_line": _against, "mark": "PROVED"},
    {"id": "n2", "claim": "If a, then b", "proof": "", "against": _against,
     "falsifier": "f2", "mark": "GUESSED"}])
_saved_out = ab_t.OUT
ab_t.OUT = Path(_tf.mkdtemp())
_m1 = imp_t.phase_audit(_FM(_reply1), [_ep], _copy.deepcopy(_mem))
assert _m1["notes"][0]["mark"] == "PROVED" and _m1["notes"][0]["proof"] == _proof
assert _m1["notes"][1]["against"] == _against
assert _m1["audit"]["contradictions_noted"] == 1, _m1["audit"]
_reply2 = json.dumps([{"id": "n1", "claim": "c", "proof": "ZZZ NOT IN THE RECORD ZZZ",
                       "against": "", "falsifier": "f", "mark": "PROVED"}])
_m2 = imp_t.phase_audit(_FM(_reply2), [_ep], _copy.deepcopy(_mem))
assert "mark" not in _m2["notes"][0] and _m2["audit"]["proved"] == 0
_good = [{"source_id": "n1", "statement": "r1", "evidence_quote": "q1", "mark": "PROVED"},
         {"source_id": "n2", "statement": "r2", "evidence_quote": "q2", "mark": "GUESSED"}]
_ok, _why = ab_t.check_migration(_m1, {"entries": _good})
assert _ok, _why
_bad1 = [_copy.deepcopy(_good[0]), _copy.deepcopy(_good[1])]
del _bad1[0]["mark"]
_ok, _why = ab_t.check_migration(_m1, {"entries": _bad1})
assert not _ok and "audit mark" in _why, _why
_bad2 = _good + [_copy.deepcopy(_good[0])]
_ok, _why = ab_t.check_migration(_m1, {"entries": _bad2})
assert not _ok and "duplicate" in _why, _why
# Step 3 Gate 2: a note's action line must be carried word for word, too
_mem3 = {"notes": [{"id": "n1", "rule": "r1", "evidence_quote": "q1",
                    "action": "when you see x, do y"},
                   {"id": "n2", "rule": "r2", "evidence_quote": "q2",
                    "action": "when you see a, do b"}],
         "store": {"facts": []}}
_good3 = [{"source_id": "n1", "statement": "r1", "evidence_quote": "q1",
           "mark": "PROVED", "action": "when you see x, do y"},
          {"source_id": "n2", "statement": "r2", "evidence_quote": "q2",
           "mark": "GUESSED", "action": "when you see a, do b"}]
_ok, _why = ab_t.check_migration(_mem3, {"entries": _good3})
assert _ok, _why
_bad3 = _copy.deepcopy(_good3)
del _bad3[0]["action"]
_ok, _why = ab_t.check_migration(_mem3, {"entries": _bad3})
assert not _ok and "action line" in _why, _why
print("Step 3 Gate 2 check OK: carried action lines pass; a dropped action line fails")
_reply3 = json.dumps([
    {"id": "n1", "claim": "If x, then y", "proof": _proof, "against": "",
     "falsifier": "the opposite event", "falsifier_found": _against,
     "mark": "PROVED"},
    {"id": "n2", "claim": "If a, then b", "proof": "", "against": "",
     "falsifier": "some event", "falsifier_found": _against, "mark": "GUESSED"}])
_m3 = imp_t.phase_audit(_FM(_reply3), [_ep], _copy.deepcopy(_mem))
assert "mark" not in _m3["notes"][0], "a PROVED mark whose falsifier happened must be dropped"
assert _m3["notes"][1]["falsifier_found"] == _against
assert _m3["audit"]["falsifiers_found"] == 1, _m3["audit"]
print("audit v3 falsifier check OK: PROVED-with-falsifier-found dropped; GUESSED keeps the found line")
_reply4 = json.dumps([{"id": "n1", "claim": "c", "proof": _proof, "against": "",
                       "falsifier": "f", "falsifier_found": "", "mark": "PROVED"}])
_m4 = imp_t.phase_audit(_FM(_reply4), [_ep], _copy.deepcopy(_mem))
assert "mark" not in _m4["notes"][0], "a PROVED mark without closest_line must be dropped (fix 4)"
assert _m1["notes"][0]["closest_line"] == _against and _m1["audit"]["closest_shown"] == 1, _m1["audit"]
print("fix 4 check OK: PROVED without the closest line is dropped; the shown line is stored and counted")
ab_t.OUT = _saved_out
print("VNext2 unit test OK: audit2 stores support/contradiction/falsifier and drops fake lines; Gate 2 catches a lost mark and a duplicate id")

# ---- unit tests: per-arm tags + the whole-bundle Arm E shuffle ----
_core_txt = (TEST / "agi_brick_groq.py").read_text()
_imp_txt = (TEST / "improve.py").read_text()
assert 'step2-{name}' in _core_txt, "phase_arms per-arm tag missing"
assert 'step2-{name}' in _imp_txt, "check-plays per-arm tag missing"
assert '"step2-D"' in _core_txt and '"step2-E"' in _core_txt
assert "in_play_marks_by_arm" in Path("AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_RESUME_LIFE12_on_Kaggle.ipynb").read_text()
_emem = {"format_notes": "t", "entries": [
    {"source_id": "n1", "statement": "stmt one", "evidence_quote": "quote one", "mark": "PROVED"},
    {"source_id": "n2", "statement": "stmt two", "evidence_quote": "quote two", "mark": "GUESSED"},
    {"source_id": "n3", "statement": "stmt three", "evidence_quote": "quote three", "mark": "PROVED"}]}
_sh = ab_t._shuffled_mem(_emem)
assert [e["source_id"] for e in _sh["entries"]] == ["n1", "n2", "n3"], "ids must stay in place"
assert _sh["entries"][0]["statement"] == "stmt two", "the statement field rotates"
assert _sh["entries"][0]["evidence_quote"] == "quote three", \
    "v2: each field rotates on its OWN offset - entry 0's quote comes from a different entry than its statement"
assert _sh["entries"][0]["mark"] == "GUESSED", "the audit mark rotates on its own offset too"
assert all(not (e["statement"] == o["statement"] and e["evidence_quote"] == o["evidence_quote"])
           for e, o in zip(_sh["entries"], _emem["entries"])), \
    "no entry may keep its own statement AND its own quote together"
assert sorted(e["statement"] for e in _sh["entries"]) == sorted(e["statement"] for e in _emem["entries"]), \
    "the text pool is preserved - only the pairings break"
assert _emem["entries"][0]["statement"] == "stmt one", "the original memory must not be mutated"
print("unit tests OK: per-arm tags in arms + check plays; Arm E v2 breaks each entry's insides")


# ---- RESUME-specific asserts: Life 12's state was carried, not redone ----
_all_out = ""
for _c in nb.cells:
    for _o in _c.get("outputs", []):
        if _o.get("output_type") == "stream":
            _all_out += "".join(_o.get("text", []))
assert "LIFE 12 RESUME DATA restored" in _all_out, "the restore cell did not run"
# no-replay proofs from the run's own prints: each of these lines is
# printed ONLY when the phase actually plays
assert "[learn] L1 attempt" not in _all_out, "learning was replayed"
assert "[arm A] L1:" not in _all_out, "Arm A was replayed"
assert "[ablation]" not in _all_out, "the ablation was re-run instead of carried"
assert "[arm B] wins" not in _all_out, "Arm B was replayed instead of carried"
assert "[practice2]" not in _all_out, "the ladder ran instead of being skipped"
assert "[arm C] wins" in _all_out, "Arm C never played"
assert "[arm D] wins" in _all_out, "Arm D never played"
assert "[arm E] wins" in _all_out, "Arm E never played"
print("no-replay proofs OK: no [learn]/[arm A]/[ablation]/[arm B]/[practice2] play lines; [arm C]/[arm D]/[arm E] played")
_arm_a_r = json.loads((data / "arm_a.json").read_text())
_scores_r = [r["score"] for r in (_arm_a_r if isinstance(_arm_a_r, list) else _arm_a_r.get("levels", []))]
assert _scores_r == [98, 95, -35], f"Arm A's Life 12 result was not carried: {_scores_r}"
_arms_r = json.loads((data / "arms.json").read_text())
_filed = json.loads((HERE / "kaggle_runs" / "kaggle_run_world2_vnext12_2026-12-05"
                     / "gemini_life_data" / "arms.json").read_text())
assert _arms_r["B"] == _filed["B"], "Arm B's carried entry changed - it must stay exactly as filed"
assert set(_arms_r) == {"B", "C", "D", "E"}, f"arms after resume: {sorted(_arms_r)}"
_c2 = json.loads((data / "checks2.json").read_text())
_p2 = _c2["probe2"]
assert _p2["finished"] is True and _p2["passed"] is True, _p2
assert len(_p2["history"]) == 1, "the probe was re-run - the resume failed"
assert _p2["best_score"] == 74, _p2
_m1r = json.loads((data / "memory_v1.json").read_text())
assert _m1r["audit"]["proved"] == 7 and _m1r["audit"]["guessed"] == 0, \
    "Life 12's audit was redone - the resume failed"
# Step 3 carry is preserved, not redone: every note's action line is in its entry
_m2r = json.loads((data / "memory_v2.json").read_text())
assert len(_m1r["notes"]) == 7 and len(_m2r["entries"]) == 73, "memory size changed"
for _n in _m1r["notes"]:
    _hit = [e for e in _m2r["entries"] if str(e.get("source_id")) == _n["id"]]
    assert _hit and _n["action"] in json.dumps(_hit[0], ensure_ascii=False), \
        f"note {_n['id']}'s action line did not survive the resume"
print("Step 3 carry OK: 7/7 notes carry an action line, 7/7 crossed word for word")
_logs_r = json.loads((data / "learning_logs.json").read_text())
assert len(_logs_r) == 20, f"learning was redone: {len(_logs_r)} entries"
assert {e["level"] for e in _logs_r} == {"L1", "L2", "L3", "L5"}, "learning levels changed"
for _lv in ("L1", "L2", "L3", "L5"):
    assert sum(1 for e in _logs_r if e["level"] == _lv) == 5, f"{_lv} attempt count changed"
_saved_shell = (HERE / "kaggle_runs" / "kaggle_run_world2_vnext12_2026-12-05"
                / "gemini_life_data" / "shell_v2.py").read_text()
assert (data / "shell_v2.py").read_text() == _saved_shell, \
    "the exam shell is not Life 12's own shell (the one Arm B played with)"
assert r2.get("ladder_bar_v1_total") is None and r2.get("ladder_best_total") is None, r2
assert "ladder never ran in Life 12" in (r2.get("ladder_decision") or ""), r2
print("RESUME asserts OK: state carried (Arm A 98/95/-35, Arm B filed entry exact, ablation valid carried, "
      "audit 7/7 kept, probe untouched at 1 try best 74, learning untouched at 20 episodes, "
      "Step 3 carry 7/7 kept, ladder skipped by the seeded done state), "
      "only arms C/D/E + check plays ran, on Life 12's own shell")

print("GEMINI WORLD2-VNEXT2 RESUME-LIFE12 NOTEBOOK TEST PASSED - Life 12 state restored and carried, "
      "only the missing exam arms executed in the notebook (arms C/D/E, check plays), summary "
      "written, export zipped, no keys in log or zip")
print("NOTE: oracle transport = plumbing proof only, never a real result.")
