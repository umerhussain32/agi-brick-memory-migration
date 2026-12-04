"""Patch the fresh closed-book rig copy: point it at the closed-book
notebook and add the World 2 feedback-regime asserts.
(Regime asserts verify the written gridworld.py directly: arm result
files keep no step logs, so silence is proven on the module itself,
plus the teaching side on the full learning logs.)"""
from pathlib import Path

HERE = Path(__file__).parent
p = HERE / "test_gemini_closedbook_notebook.py"
s = p.read_text()

s = s.replace("AGI_Brick_Life_GEMINI_IMPROVED_on_Kaggle.ipynb",
              "AGI_Brick_Life_GEMINI_CLOSED_BOOK_on_Kaggle.ipynb")
s = s.replace("Notebook test rig for", "Notebook test rig (World 2 closed-book) for")
s = s.replace('print("GEMINI IMPROVED NOTEBOOK TEST PASSED',
              'print("GEMINI CLOSED-BOOK NOTEBOOK TEST PASSED')

anchor = 'log = (data / "api_calls.jsonl").read_text()'
assert s.count(anchor) == 1
regime = '''# World 2 regime: teaching in learning (full logs), and the world module
# itself verified directly - arm result files keep no step logs, so the
# silence is proven on the written gridworld.py from this very run.
learn_fb = [e["feedback"] for ep in logs for e in ep["log"]]
assert any("warm-proof" in fb for fb in learn_fb), \\
    "the world's own teaching feedback missing in learning"
assert not any("strong heat" in fb for fb in learn_fb), \\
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

'''
s = s.replace(anchor, regime + anchor)
p.write_text(s)
import ast
ast.parse(p.read_text())
print("closed-book rig patched and parses OK")
