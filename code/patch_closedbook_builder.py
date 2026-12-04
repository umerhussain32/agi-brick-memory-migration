"""Patch the fresh closed-book builder copy into the World 2 builder.
All long texts are injected via repr() so quoting cannot break."""
from pathlib import Path

HERE = Path(__file__).parent
p = HERE / "build_gemini_closedbook_notebook.py"
s = p.read_text()

block = (HERE / "world2_block.txt").read_text()
intro = (HERE / "world2_intro.txt").read_text()

# 1) docstring
i0 = s.index('"""')
i1 = s.index('"""', i0 + 3) + 3
new_doc = ('"""Build AGI_Brick_Life_GEMINI_CLOSED_BOOK_on_Kaggle.ipynb.\n\n'
           'WORLD 2 - the closed-book life (Umer\'s order, 2026-11-27, after\n'
           'Lives 8-9 showed Gemini re-learning the simple world DURING the\n'
           'exam from its step feedback, so empty-memory Arm C won 3/3\n'
           'twice). Same improved design, same maps, same rules - only the\n'
           'feedback regime changes, via a patched gridworld.py embedded in\n'
           'this book (groq_life/gridworld.py itself is untouched):\n\n'
           '- teaching phases (Phase 1 learning, Phase 5b ladder): the\n'
           '  world\'s ORIGINAL feedback, exactly as World 1 - nothing\n'
           '  added. (Signs were tried in one run on 2026-11-27 and ruled\n'
           '  out by Umer the same day: "not in AGI brick". That run is\n'
           '  filed marked not-counted.);\n'
           '- exam phases (Arm A, probe, arms B/C/D, ablation, check plays):\n'
           '  SILENT. Pickups unnamed, a shielded ember step is a plain\n'
           '  move, death gives no reason. Identical for every arm; only\n'
           '  the carried memory can differ.\n\n'
           'Phase cells set the mode through gw.set_feedback_mode(...).\n'
           'The local deliverable carries PLACEHOLDER keys only.\n'
           '"""')
s = s[:i0] + new_doc + s[i1:]

# 2) inject the two long texts as repr literals after the lc line
anchor = 'lc = live["cells"]  # 5 step-3 md, 14 board md, 15 board code are reused'
assert anchor in s
inject = (anchor + "\n\nWORLD2_BLOCK = " + repr(block) +
          "\n_INTRO_TEXT = " + repr(intro))
s = s.replace(anchor, inject)

# 3) intro cell: replace the first md append with _INTRO_TEXT
a = s.index('cells.append(md("""# AGI Brick')
b = s.index('"""))', a) + len('"""))')
s = s[:a] + 'cells.append(md(_INTRO_TEXT))' + s[b:]

# 4) writefile(): patch gridworld.py on embed
old_wf = ('def writefile(name):\n'
          '    body = (SRC / name).read_text()\n'
          '    return code(f"%%writefile {name}\\n" + body)')
new_wf = ('def writefile(name):\n'
          '    body = (SRC / name).read_text()\n'
          '    if name == "gridworld.py":\n'
          '        assert body.count(\'"feedback": self.feedback,\') == 1\n'
          '        assert "@dataclass\\nclass GridWorld:" in body\n'
          '        body = body.replace(\'"feedback": self.feedback,\',\n'
          '                            \'"feedback": _feedback_out(self),\')\n'
          '        body = body.replace("@dataclass\\nclass GridWorld:",\n'
          '                            WORLD2_BLOCK + "\\n@dataclass\\nclass GridWorld:", 1)\n'
          '    return code(f"%%writefile {name}\\n" + body)')
assert old_wf in s
s = s.replace(old_wf, new_wf)

# 5) Setup cell: import gridworld as gw + regime print
old_imp = 'import improve2 as imp2\n'
assert s.count(old_imp) == 1
s = s.replace(old_imp, 'import improve2 as imp2\nimport gridworld as gw\n')
old_done = 'print("Setup done. Now run the phases in order: 1, 2, 2b, 3, 4, 5, 5b, 6, 6g, 7.")'
assert s.count(old_done) == 1
s = s.replace(old_done,
              'print("World 2 regime: the world\'s own feedback in Phases 1 and 5b (nothing added); '
              'SILENT in Phases 3, 5, 6, 6g (the exam).")\n' + old_done)

# 6) phase cells: set the feedback mode right after each phase header
modes = [
    ('# ================= PHASE 1 - LEARNING PLUS (V1 lives L1, L2, L3, L5) =================',
     'gw.set_feedback_mode("teaching")  # World 2: learning uses the world\'s own feedback - nothing added'),
    ('# ================= PHASE 3 - ARM A (V1 + own memory) =================',
     'gw.set_feedback_mode("silent")    # World 2: the exam is silent'),
    ('# ================= PHASE 5 (ROUND 2) - V2 SHELL, WITH ITS OWN PROBE RECORD =================',
     'gw.set_feedback_mode("silent")    # World 2: the entry probe is silent'),
    ('# ================= PHASE 5b (ROUND 2) - THE PRACTICE LADDER =================',
     'gw.set_feedback_mode("teaching")  # World 2: the ladder is homework - it may teach'),
    ('# ================= PHASE 6 - ABLATION + ARMS B / C / D =================',
     'gw.set_feedback_mode("silent")    # World 2: the exam is silent'),
    ('# ================= PHASE 6g - CHECK PLAYS (the exam, 2 more times) =================',
     'gw.set_feedback_mode("silent")    # World 2: the exam is silent'),
]
for header, line in modes:
    assert s.count(header) == 1, header
    s = s.replace(header, header + '\n' + line)

# 7) output filename
old_out = 'out = HERE / "AGI_Brick_Life_GEMINI_IMPROVED_on_Kaggle.ipynb"'
assert s.count(old_out) == 1
s = s.replace(old_out, 'out = HERE / "AGI_Brick_Life_GEMINI_CLOSED_BOOK_on_Kaggle.ipynb"')

p.write_text(s)
import ast
ast.parse(p.read_text())
print("closed-book builder patched and parses OK")
