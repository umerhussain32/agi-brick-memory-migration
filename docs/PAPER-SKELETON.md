# Paper skeleton — the self-rewriting memory brick (workshop / conference draft)

Status: DRAFT SKELETON, prepared 2026-12-02. Not submitted anywhere. No paper
draft existed before this file. Life 9 (resumed exam, kernel v11) and Life 10
(resumed exam, kernel v13) are DONE — their rows are filled from the
downloaded run files.

Author: Umer Hussain (sole human author). AI assistance (Muse) to be declared
plainly in the paper, per venue rules — AI cannot be an author.

## Where this paper goes (Umer's question, answered 2026-12-02)

- NOW — a workshop / short conference paper (4–10 pages). It fits because the
  method is complete, the crossing result is proved, and the B-vs-C answer is
  honestly mixed. Cost: usually no publishing fee; only registration if
  attending.
- LATER — a journal paper, when the B-vs-C answer is settled under the x3
  measuring and the universal library exists if built. Free target: TMLR
  (no APC). IEEE Access charges $2,160 — not our target.
- SAME WEEK as any submission — arXiv (free, arxiv.org, run by Cornell).
  It date-stamps the idea under Umer's name in a day or two.

## Title options (pick one)

1. The Memory Brick: a small model that rewrites itself and keeps what it learned
2. Memory that survives self-rewriting: a live–remember–audit–rewrite–carry–exam protocol
3. A shell can pass every gate and still score zero: what eight lives of self-rewriting taught us

## Abstract (draft, plain words)

A small language model learns a hidden-rule grid world, writes down what it
learned, rewrites its own playing program, and carries its memory into the new
program. We ask three simple questions: did the memory cross safely, how many
levels did the model's own new self win, and how many did a good program using
the same memory win? Memory crossed in every completed life under both models tried (Groq 120B
and Gemini Flash-Lite) — 9 of 9 lives in World 1 and 10 of 10 in World 2. In
World 2 the migrated self beat the empty-memory self in only 2 of 10 lives. The bottleneck moved: crossing is solved; playing is not. The sharpest
finding is Life 8, where both arms scored 0 of 9 because the new shell froze
against a wall — a failure no gate had checked for.

## 1. The question

Can a machine improve itself without forgetting who it was? The test is a
"live–remember–audit–rewrite–carry–exam" loop: the model plays an unknown
world, stores what it learned, writes its own next self (same frozen weights,
new shell code), migrates its memory across, and is examined against the same
mind with empty memory.

Purity rule (never broken): goal, legend and step history are never given in
the spec. The model must earn them itself.

## 2. Method (what to write, with file pointers)

- World: World 2 — silence, 40-step clock, levers. Three exam levels L1, L2, L3.
  Scoring: step −1, pickup +5, level win +100, death −50. A win ends at +60 or more.
- Mind: Gemini Flash-Lite (gemini-3.5-flash-lite), frozen weights.
- Arms: A = the learning mind's own body; B = migrated memory in the new V2
  shell; C = same mind, same V2 shell, memory empty; D = human-written shell
  with the migrated memory; E = shuffled-memory control.
- Gates: probe (win once on a probe level), audit (each memory rule must be
  PROVED against the record), cross-mechanic probe, ladder.
- Measuring change in Life 8: B and C each play every level 3 times (wins of 9),
  to remove luck. A, D, E still play once per level.
- Files: book `AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb`,
  run files `kaggle_runs/kaggle_run_world2_vnext*_2026-*/gemini_life_data/run_summary.json`,
  failure ledger `FAILURE_LEDGER.md`, protocol `PROTOCOL_V2.md`.

## 3. Results — the table (all numbers read from run_summary.json files)

Memory crossed in all 10 lives. Strict count: B beats C in 2 of 10 lives.

| Life | Memory crossed | Notes + facts | B wins | C wins | B beats C? |
|---|---|---|---|---|---|
| 1 | YES | 10 + 13 | 2 of 3 | 3 of 3 | NO |
| 2 | YES | 6 + 4 | 1 of 3 | 2 of 3 | NO |
| 3 | YES | 10 + 16 | 2 of 3 | 1 of 3 | YES |
| 4 | YES | 8 + 9 | 1 of 3 | 2 of 3 | NO |
| 5 | YES | 8 + 13 | 2 of 3 | 2 of 3 | NO (tie) |
| 6 | YES | 10 + 13 | 2 of 3 | 0 of 3 | YES |
| 7 | YES | 9 + 9 | 1 of 3 | 1 of 3 | NO (tie) |
| 8 | YES | 8 + 13 | 0 of 9 | 0 of 9 | NO (tie) |
| 9 | YES | 7 + 13 | 1 of 9 | 3 of 9 | NO |
| 10 | YES | 6 + 59 | 3 of 9 | 7 of 9 | NO |

Life 10 detail (resumed exam, kernel v13, 2026-12-04): A and B were carried
from the half-run, not replayed — A 3 of 3 (98, 97, 72), B 3 of 9 (L1 2 of 3,
L2 1 of 3, L3 0 of 3, scores identical to the half-run). C was newly played
and won 7 of 9 — its best World 2 life — including L3 twice (75 and 70),
so C now owns 3 of the 4 L3 wins by any exam arm. D won 1 of 3 (L2, 97),
E won 0 of 3, ablation valid. B still never won L3 in any World 2 life.

Life 8 detail (the freeze finding): B and C both 0 of 9. B's L1 plays: picked
up the key, then answered "right" into a wall for 27 straight steps in one play
and all 40 steps in another, at cell (3,2). L2: walked into fire without the
orb, died in 3–4 steps (−54). L3: 0 pickups, −40. A won 2 of 3 (98, 95) and D
won L2 (97) in the same world — so the world and the mind are fine; the shell
is the failure. The probe had passed on try 7, but no gate checked "does it
get stuck." Fix now in Life 9: Rule 12 stuck-breaker in the shell's code
(move if unmoved 4 steps) + a freeze gate (reject a shell standing on one
cell 6+ steps).

Other honest findings to include:
- The audit flaw: a false rule ("matching doors") was once marked PROVED with
  no line against it. Fix: falsifier hunt + Rule 7 (every step names the entry
  it acts on).
- The gem's use is still unknown after 9 lives: Life 8's gem note says
  "Rule: use not seen. Evidence: You picked up a shining gem. Mark: PROVED."
  L3 is still the wall for B — B has never won L3 in any World 2 life (0 of 3
  again in Life 10). But in Life 9, C won L3 once (71, 34 steps, 1 pickup) —
  the first L3 win by any exam arm in World 2 — and in Life 10 C won L3 twice
  (75 and 70). B's only win in Life 9 was one
  L1 play (85, 20 steps); C won L1 twice and L3 once. A won 2 of 3 (98, 83),
  D won 1 of 3 (L2, 95), E won 0 of 3, ablation valid.
- E still ties B, but its shuffle keeps the true rule texts in its prompt, so
  the tie cannot prove content does not matter. Say this plainly.
- D names its memory in 0 replies in every life. Say this plainly.

## 4. What this proves and what it does not

Proves: memory can cross a self-rewrite safely, every time, under audit.
Does NOT prove yet: that the memory helps the new self win. That needs a run
of YES lives (about ten straight YES would make 13 of 18 — luck alone does
that about 5 times in 100).

## 5. Related work / venues — TO FILL

Needs: 3–5 citations on self-modifying agents, memory-augmented agents, and
continual learning. Do not invent citations — find real ones before submitting.

## 6. AI-use declaration (to include in the paper)

"Muse (Meta) assisted with code, analysis and drafting. The author designed
the experiment, made all decisions, and takes full responsibility for every
claim. All results are backed by run files listed in Section 2."

## Open gaps before this can be submitted

1. Life 9 result — DONE 2026-12-03 (resumed exam, kernel v11): row filled,
   B 1 of 9, C 3 of 9, B beats C NO, strict count now 2 of 9.
   Life 10 result — DONE 2026-12-04 (resumed exam, kernel v13): row filled,
   B 3 of 9, C 7 of 9, B beats C NO, strict count now 2 of 10.
2. Related-work citations — real papers only, none invented.
3. Pick the title and the venue (workshop first, then arXiv same week).
4. One figure worth making: B-vs-C wins per life (simple bar chart, no decimals).
