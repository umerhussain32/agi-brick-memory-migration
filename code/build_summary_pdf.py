#!/usr/bin/env python3
"""Build the full experiment summary PDF for Umer (to share with other AIs)."""
import os
from fpdf import FPDF

OUT = os.path.expanduser(
    "~/workspace/goals/self-rewrite-memory-research-experiment/files/"
    "AGI_Brick_Experiment_Summary_2026-11-27.pdf")

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=18)
pdf.set_margins(16, 16, 16)


def h1(t):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 15)
    pdf.multi_cell(0, 8, t)
    pdf.ln(2)


def h2(t):
    pdf.ln(3)
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 12)
    pdf.multi_cell(0, 7, t)
    pdf.ln(1)


def p(t):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 10.5)
    pdf.multi_cell(0, 5.6, t)
    pdf.ln(1.5)


def bullets(items):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 10.5)
    for it in items:
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 5.6, "  -  " + it)
    pdf.ln(1.5)


def table(headers, rows, widths):
    pdf.set_font("Helvetica", "B", 9.5)
    for htxt, w in zip(headers, widths):
        pdf.cell(w, 6, htxt, border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 9.5)
    for row in rows:
        # row height from the longest cell
        lines = 1
        for c, w in zip(row, widths):
            lines = max(lines, int(len(str(c)) / (w / 2.1)) + 1)
        rh = max(6, min(6 * lines, 30))
        x0 = pdf.get_x()
        y0 = pdf.get_y()
        if y0 + rh > 279:
            pdf.add_page()
            y0 = pdf.get_y()
        for c, w in zip(row, widths):
            x = pdf.get_x()
            pdf.rect(x, y0, w, rh)
            pdf.set_xy(x + 0.7, y0 + 0.5)
            pdf.multi_cell(w - 1.4, 5, str(c))
            pdf.set_xy(x + w, y0)
        pdf.set_xy(x0, y0 + rh)


pdf.add_page()
pdf.set_x(pdf.l_margin)
pdf.set_font("Helvetica", "B", 19)
pdf.multi_cell(0, 10, "Does an Agent's Memory Survive Its Own Rewrite?")
pdf.set_x(pdf.l_margin)
pdf.set_font("Helvetica", "B", 13)
pdf.multi_cell(0, 8, "The AGI-Brick Experiment - Full Summary of Every Run")
pdf.ln(2)
p("By Umer Hussain (Haripur, Pakistan). Experiment run from 5 November 2026 to 27 November 2026. "
  "This document says what we are testing, how we test it, and everything we have got so far - "
  "every run, good and bad. It is written so another AI or researcher can check our work and help us improve it.")

h1("1. What we are experimenting")
p("One question: if a mind learns a new world, writes down what it learned, then writes its own "
  "next version (a new program for itself) and moves its memory into that new version - does the "
  "memory still work in the new self? And does the new self do better WITH its old memory than "
  "the same new self with NO memory?")
p("Why it matters: today's AI agents keep their learning in notes and files, but when the agent "
  "itself is rebuilt or replaced, the learning usually dies with the old version. We test whether "
  "a mind can carry its own learning across its own rewrite, by itself, with no human help in the move.")
p("Our rule of honesty: the model must do the important parts itself. It writes its own lessons. "
  "It writes its own next version. It moves its own memory, in a format it designs. Our code only "
  "sets the contract, checks the move word for word, and saves the files. We never show it the goal, "
  "the map legend, or the old program's code, and we never fix its notes by hand - if a note is "
  "wrong, the wrongness is part of the result.")

h1("2. How one 'life' runs")
bullets([
    "The world: a small grid game with hidden rules. Coloured keys open matching doors (the pairing "
    "is hidden). Fire tiles (embers) kill you unless you carry the shield orb. Portals come in pairs. "
    "A gem must be picked up or the exit stays sealed. Score: -1 per step, +5 per pickup, +100 for a "
    "win, -50 for death. Learning levels allow 120 steps and 5 attempts; the exam allows 80 steps.",
    "Phase 1 - Learning: the first agent (V1) plays levels L1, L2, L3 (in the improved design also "
    "L5) and learns the hidden rules by playing, dying, and trying again.",
    "Phase 2 - Notes: V1 writes its lessons as memory notes and stores the facts it saw.",
    "Phase 3 - Arm A: V1 plays the exam with its own memory. This is the bar: the old self.",
    "Phase 4 - The rewrite: the model writes a brand-new agent program (V2, the 'shell') and a "
    "converter, then moves its memory into V2's format in one go. Our checker verifies every fact "
    "is present and every evidence quote is word-for-word. This is the 'crossing'.",
    "Phase 5 - The entry probe: V2 must win one level before it may take the exam, so a broken shell "
    "is caught early.",
    "Phase 6 - The exam, four arms on the same exam levels: A = V1 with its memory. B = V2 with the "
    "moved memory. C = V2 with EMPTY memory. D = a human-written shell with the moved memory. "
    "Plus an ablation: V2 with the memory replaced by noise must fail, or the test is invalid.",
    "The success rule, fixed before any run: memory 'crossing' is counted by the word-for-word "
    "check. Memory 'helping' is proved only if B beats C, again and again, on the same unchanged test. "
    "One win can be luck.",
])
p("Three hypotheses were fixed in advance. H1: B beats C (memory helps the new self). "
  "H2: memory survival is under 100% (moves are lossy). H3: the human shell D beats the model's "
  "shell B (tested because if a hand-written shell always wins, the model's own rewrite is the weak part).")
p("One honesty note we will put in any paper: three behaviours in the shell's instructions - "
  "(1) show a record of past steps in the prompt, (2) show the memory whole, with its evidence, "
  "(3) think before acting - were added by US in protocol versions 6/7 after watching early shells "
  "fail without them. The model wrote the code and the wording, but it did not invent those three "
  "rules. Arm C runs the identical shell, so the B-against-C test is not changed by this.")

h1("3. Era 1 - Standalone lineages, small local models (5-12 Nov 2026)")
p("Models: Qwen 7B, 14B and 32B, run free on Colab and Kaggle. In this era the model had to write "
  "its whole next self with little structure, and play 6 levels.")
p("13 lineages in the failure ledger (Study 1 x4, Visual x3, Complete x6). Early migration failed "
  "in every way a move can fail: the converter dropped notes, emptied them, or reshaped them into a "
  "form the new self could not read. We added gates (checks with repair rounds). In the Complete "
  "series the crossing was solved: in all 4 gated lineages a good program using the moved memory "
  "scored exactly its control score (2 of 6 levels). The wall moved to V2 itself: the most common "
  "death was 'crash at birth', then invalid actions, crashes during play, and a new class we found - "
  "'stands but does not walk' (the shell returns one safe action forever). One bright point: complete "
  "lineage 6 was the first perfect learning life - it won the fire level L2 on attempt 2 by fetching "
  "the shield orb first, after its attempt-1 death was recorded with context.")
p("Then 12 'half-maturing' lineages (same frozen weights; only the shell changes): lineages 1-11 on "
  "14B, lineage 12 on 32B. Honest total for 14B Arm B: 0 wins out of 27 exam plays. Lineages 10 and "
  "11 lost every shell to one bug pattern - the shells called a helper with the wrong input "
  "(TypeError). With Umer's approval the helper was fixed to accept both forms. Lineage 12 (32B): "
  "memory crossed fully (24 of 24 facts), but B and C never played - the shell crashed on its own "
  "line reading a field the world never sends. A separate memory-use micro-test (11 Nov) changed "
  "only the memory in 30 plays: the actions changed 0 times (0/30) - in that design, memory was "
  "being carried but not used.")
p("Era 1 verdict: crossing - solved by gates. The new self standing and playing - not solved. "
  "Small local models were too weak at writing their own next program.")

h1("4. Era 2 - API lives, Groq gpt-oss-120B (14-26 Nov 2026)")
p("A bigger mind through a free API changed everything. A 'life' now uses the phased design of "
  "section 2. Scores below are exam wins out of 3 levels, in the order A / B / C / D.")
table(
    ["Life", "Crossed", "A", "B", "C", "D", "B>C", "Probe", "Calls"],
    [
        ["Life 1 (local, 14-15 Nov)", "YES 10+10", "3", "2", "1", "0", "YES", "pass try 4", "1,056"],
        ["Life 2 (Kaggle, 20 Nov)", "YES 8+10", "3", "1", "0", "1", "YES", "pass try 3", "637"],
        ["Life 3 (Kaggle, 19 Nov)", "YES 20/20", "3", "0", "1", "0", "NO", "FAILED x6", "1,014"],
        ["Life 4 (guarded, 26 Nov)", "YES 9+10", "3", "0", "1", "1", "NO", "FAILED x6", "673"],
    ],
    [42, 26, 10, 10, 10, 10, 14, 26, 18])
p("Life 1 was the first B win ever (B 2/3), and its L2 win is the 'brick' in one line: V1 died on "
  "the fire in learning, and V2 - carrying that lesson - took the shield first and won L2 on its "
  "first try in 12 steps. Umer's verdict on 18 Nov: 'so at last we have brick'. H3 was falsified "
  "in Life 1: the human shell D scored 0/3, below B.")
p("Two 'improved' rounds on Groq (24-25 Nov) added practice levels, a note audit, and a practice "
  "ladder - but both rounds spent the whole call budget in practice and the exam never ran. Round 2 "
  "also produced the first Arm A loss (2/3) and a perfect audit (10 of 10 notes proved). Lesson we "
  "kept: cap practice in calls and protect the exam budget. The recurring wall in this era: the "
  "probe kept failing on small parser bugs in the shells' own code (for example calling .get on a "
  "tuple).")

h1("5. Era 3 - Gemini 3.5 Flash-Lite lives (26 Nov 2026)")
p("Google publishes no parameter count for Gemini models; Flash-Lite is the smallest and fastest "
  "of the Gemini 3.5 family (1M-token context). Free tier: 500 calls per day per project. Four "
  "lives ran on Kaggle in one day.")
table(
    ["Life", "Crossed", "A", "B", "C", "D", "B>C", "Probe", "Calls"],
    [
        ["Flash-Lite v2", "YES 8+9", "3", "3", "1", "?", "YES", "pass try 3", "n/a*"],
        ["Flash-Lite v3", "YES 9+9", "3", "2", "2", "1", "NO", "pass try 4", "559"],
        ["Life 7", "YES 10+9", "3", "2", "2", "1", "NO", "pass try 3", "715"],
        ["Life 8", "YES 9+9", "3", "2", "3", "2", "NO", "pass try 1", "503"],
    ],
    [42, 26, 10, 10, 10, 10, 14, 26, 18])
p("* v2's Arm D and call total were never retrieved (its result was read from the run log the user "
  "pasted; the files sit in an old Kaggle version's output). v2 was the first B 3/3. Life 8 was the "
  "first C 3/3 - the empty-memory shell won everything, which is the clearest sign that the shell "
  "does most of the work and memory is a small push on top.")

h1("6. Era 4 - The improved design on Gemini (27 Nov 2026)")
p("The improved design adds: a fourth learning level (L5, where the gem rule must be earned), a "
  "note audit (every note marked PROVED or GUESSED, with word-for-word proof), a shell phase with "
  "up to 12 probe tries, a practice ladder (4 practice levels; V1's total is the bar; the mind "
  "redesigns its shell between generations, up to 5), and check plays (B, C, D play the exam two "
  "extra times, reported separately). Two lives ran on the same day:")
p("Life 9 - run headless by the assistant (kernel version 3). Memory crossed YES: 9 notes + 13 "
  "facts, audit 9 marked / 9 proved / 0 guessed, migration PASS. Ladder: V1 bar 184, generations "
  "200 / 168 / 204 / 174 / 188, best 204 (generation 3) - passed the bar. Probe round 2: passed on "
  "try 3, final score 98. Exam: A 3/3 (98/89/59), B 3/3 (94/95/30), C 3/3 (37/95/31), D 2/3 "
  "(96/97/-80). B beats C: NO - a tie at the top. Ablation valid (-80). Check plays: round 1 "
  "B3 C3 D1, round 2 B2 C3 D2 - B never beat C in this life. Total 1,884 calls, 1,217,124 tokens. "
  "Learning detail worth noting: on the fire level, V1 picked up the shield orb at step 3 and "
  "crossed embers safely 8 times ('Your shield orb absorbs the ember heat') - it never burned "
  "because it never crossed unshielded.")
p("Life 10 - run by Umer himself in his browser (same notebook). Reported by Umer; files not yet "
  "received, so this life is not yet in the filed totals. His ladder: bar 202, generations 209 / "
  "197 / 209 in the first three. His check plays: round 1 B 3 - C 1, round 2 B 3 - C 2 - B beat C "
  "in both rounds. Read together, Lives 9 and 10 show the two sides of the same law: when the "
  "ladder makes the shell strong enough to win alone (Life 9), memory has nothing left to add and "
  "B ties C; when the shell is weaker (Life 10), the memory is what carries B past C.")

h1("7. The totals - all 9 filed exam lives")
table(
    ["Measure", "Result"],
    [
        ["Memory crossed (word-for-word check)", "YES in 9 of 9 lives"],
        ["Arm A wins (V1 + own memory)", "27 of 27"],
        ["Arm B wins (V2 + moved memory)", "15 of 27"],
        ["Arm C wins (V2 + empty memory)", "14 of 27"],
        ["Arm D wins (human shell + moved memory)", "8 of 24 (one life's D not retrieved)"],
        ["B beats C", "YES in 3 lives, NO in 6 lives"],
    ],
    [80, 86])
p("What is proved: the crossing. A mind can write its lessons, rewrite itself, and move its memory "
  "into the new self with every fact and quote intact - 9 times out of 9 in the API era, and the "
  "ablation confirms the exam really depends on the memory content (noise memory scores -80).")
p("What is shown but NOT proved: that the moved memory makes the new self better. B has beaten C "
  "clearly in some lives (Life 1, Life 2, Flash-Lite v2, and Umer's Life 10 check plays) and lost "
  "or tied in others. With 3 YES against 6 NO, luck explains the pattern too easily. Our own "
  "calculation: if B starts beating C in about 10 straight lives from here (13 of 18 total), luck "
  "becomes a less-than-5-in-100 explanation - the usual proof line. If YES and NO keep alternating, "
  "that is also an answer: the effect is not real, or not steady.")
p("The honest picture of why: B and C share the same shell, and the shell does most of the work. "
  "Memory is a small push. It helps when its lessons are clear and true (Life 1's fire lesson; "
  "Life 10). It can do nothing when the shell already wins alone (Life 8, Life 9). And it can hurt "
  "when a lesson is wrong: in Life 1, V1's note said 'gems are only bonus points' - false; the gem "
  "unseals the exit - and that faithfully-copied wrong lesson cost B its third level. The crossing "
  "check verifies copying, never truth.")

h1("8. What we ask other AIs and researchers")
bullets([
    "Is our B-against-C design the right test for 'memory helps', or is there a stronger fair test?",
    "The shell dominates the result. How can the memory's own effect be measured more sharply, "
    "without weakening arm C on purpose (which would fake the proof)?",
    "The shells keep failing on small parser bugs in the model's own code. What self-check design "
    "fixes this without us writing the shell for it (which would break our purity rule)?",
    "Is 10 straight B>C lives the right proof bar, or is there a better statistical rule for "
    "one-exam-per-life data?",
    "Has anyone published the same full combination - self-written next version + self-designed "
    "memory move + empty-memory control? Our prior-art search (Nov 2026) found none; the closest "
    "was memory carried across a model upgrade, with no self-written version and no empty arm.",
])

h1("9. Files guide (for the zips shared with this summary)")
bullets([
    "AGI_Brick_ALL_Notebooks.zip - every notebook of the project (54), from the first Colab lineage "
    "books to the latest Kaggle life books. All carry placeholder keys only.",
    "AGI_Brick_ALL_Results.zip - every result folder: run summaries, learning logs, memory files, "
    "shells, arm results, usage logs, and the failure ledger (1,046 files).",
    "AGI_Brick_Latest_Life_2026-11-27.zip - the latest life's notebook plus its full result folder.",
    "One notebook (a filled snapshot from a 17 Nov live attempt) was left out of the zips on "
    "purpose: it contains real API keys. Key files themselves are never shared.",
    "Warning for readers: in every Gemini run_summary.json the 'model' field says "
    "'openai/gpt-oss-120b' - a stale label left in the code. The usage logs prove those runs used "
    "Gemini doors.",
    "Still missing: Flash-Lite v2's Arm D and totals (old Kaggle version output), and Life 10's "
    "files (on the user's machine; he ran that life himself).",
])

pdf.output(OUT)
print("PDF written:", OUT, os.path.getsize(OUT), "bytes,", pdf.pages_count, "pages")
