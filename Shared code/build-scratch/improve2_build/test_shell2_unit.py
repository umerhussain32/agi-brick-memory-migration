"""Direct tests of improve2.phase_shell2 with a scripted fake mind:
(1) a lost probe hands the mind its OWN probe record + the best shell to
    edit on the next try, and a later win is recorded;
(2) the shell token cap stops the tries and keeps candidate zero.
Plumbing proof only - no real mind is involved."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/home/hatch/workspace/research/memory-migration/groq_life")
import agi_brick_groq as ab
import improve2 as imp2
from test_stub_run import FakeMind, TEST_SHELL

FIX = Path("/home/hatch/workspace/research/memory-migration/kaggle_runs/kaggle_run_improved_2026-11-24")
BASE = Path("/home/hatch/workspace/research/memory-migration/improve2_build/unit_test")


def stage(tmp):
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    for name in ("memory_v2.json", "checks.json", "shell_v2.py",
                 "self_advice.txt", "learning_logs.json"):
        shutil.copy2(FIX / name, tmp / name)
    ab.OUT = tmp
    return json.loads((FIX / "learning_logs.json").read_text()), \
        json.loads((FIX / "memory_v2.json").read_text())


class ScriptedMind:
    """ask(tag='shell') -> the known-good stub shell. model_fn plays badly
    (always 'wait') for the first `bad_calls` calls, then plays the oracle."""
    def __init__(self, out, bad_calls):
        self.oracle = FakeMind(out)
        self.bad_calls = bad_calls
        self.step_calls = 0
        self.shell_prompts = []
        self.default_tag = "step"

    def ask(self, prompt, tag="step", max_tokens=160, temperature=0.1):
        if tag == "shell":
            self.shell_prompts.append(prompt)
            return TEST_SHELL
        return self.oracle.ask(prompt, tag=tag, max_tokens=max_tokens,
                               temperature=temperature)

    def model_fn(self, prompt, max_new_tokens=160, temperature=0.1, tag=None):
        self.step_calls += 1
        if self.step_calls <= self.bad_calls:
            return "I am at the start.\nI hold nothing yet.\nMy plan: stay put.\nwait"
        return self.oracle.model_fn(prompt, max_new_tokens=max_new_tokens,
                                    temperature=temperature, tag=tag)


# ---------- test 1: lose, learn from own record, win
tmp = BASE / "t1"
logs, mem_v2 = stage(tmp)
mind = ScriptedMind(tmp, bad_calls=80)  # first probe episode = 80 waits = timeout
src, checks2 = imp2.phase_shell2(mind, logs, mem_v2)
p2 = checks2["probe2"]
assert p2["passed"] is True, p2
assert len(p2["history"]) == 2, p2["history"]
assert p2["history"][0]["stage"] == "probe" and p2["history"][0]["won"] is False
assert len(mind.shell_prompts) == 2
second = mind.shell_prompts[1]
assert "YOUR OWN PROBE GAME" in second, "probe record missing from try 2 prompt"
assert "did wait ->" in second, "probe record lines missing"
assert "YOUR BEST SHELL SO FAR" in second, "edit-the-best block missing from try 2"
assert (tmp / "shell_v2.py").exists()
print("TEST 1 PASSED: lost probe -> own record + best shell fed back -> probe won on try 2")

# ---------- test 2: token cap keeps candidate zero
tmp = BASE / "t2"
logs, mem_v2 = stage(tmp)
r1_shell = (tmp / "shell_v2.py").read_text()
cap = imp2.SHELL_TOKEN_CAP
imp2.SHELL_TOKEN_CAP = 0
try:
    mind = ScriptedMind(tmp, bad_calls=10 ** 9)  # the probe never wins
    src, checks2 = imp2.phase_shell2(mind, logs, mem_v2)
finally:
    imp2.SHELL_TOKEN_CAP = cap
p2 = checks2["probe2"]
assert p2["passed"] is False and p2["decision"] == "shell token cap reached", p2
assert len(p2["history"]) == 1, p2["history"]
assert (tmp / "shell_v2.py").read_text() == r1_shell, "candidate zero must stay the exam body"
print("TEST 2 PASSED: token cap stopped the tries after attempt 1; round-1 best shell kept")
print("ALL SHELL2 UNIT TESTS PASSED")
