# Step 1 — Learning plays the full attempt budget (spec, 2026-12-03)

**Decision:** Umer, 2026-12-03. Of the three B-beats-C steps, build them one by
one — Step 1 first, then Step 3 (note action lines), then Step 2 (the shell
must win practice levels). Built into the World 2 VNext2 book the same day.
First life on it: Life 10 (launch planned 2026-12-04, 12:45 PM PKT).

## The finding it answers

The diagnosis of all 17 filed lives (2026-12-03) found the gem's use in the
memory of NO life. Root cause is structural: learning stopped each level at
its first win, so the mind only ever lived winning paths. A winning path
takes the gem before it ever tries the exit — so the event "the exit will
not open without the gem" is never lived, and a lesson never lived can never
be written into the notes. L3, the level where that lesson pays, is the
level B has never won in World 2 (0 of 13 plays).

## What changes

One patch: `patch_learn_full_budget` in `vnext_patches.py`, applied by
`build_gemini_vnext2_notebook.py` to `agi_brick_groq.py` at build time
(groq_life itself is never touched). It changes `phase_learn` only:

1. The attempt loop was `while attempts < LEARN_ATTEMPTS and not won:` —
   it is now `while attempts < LEARN_ATTEMPTS:`. Attempts continue after a
   win until the budget (LEARN_ATTEMPTS = 5 per level) is used.
2. A level counted as "done" if it had any win in the logs (the resume
   seam). It now counts as done only when its budget is used, so a resumed
   run also tops a won level up to the full budget.
3. The now-dead `won` flag assignments are removed. Nothing else in the
   function moves: episodes are appended and saved to learning_logs.json
   after every attempt, exactly as before — wins, deaths and time-outs all
   logged in the same shape.

Learning levels are unchanged: L1, L2, L3, L5 (LEARN_LEVELS, via
phase_learn_plus). Preserved around the change: the learning_cut marking
(a level never played is still marked loudly), the 240-second one-retry on
BudgetExhausted in phase_learn_plus, and all per-phase spend caps.

## What does NOT change

- The world, its rules, its maps. Learning feedback is still the world's
  own (World 2 teaching regime) — nothing added, nothing removed.
- The exam: silent feedback, 40-step clock, L1–L3, B/C at 3 plays per
  level, A/D/E at one play per level. Arm C is untouched in every way.
- Notes, audit, migration (Gate 1 + Gate 2), shell writing, the probe and
  its gates, the ladder, the arms, the ablation, the summary. The strict
  World 2 count continues — this is a machinery change between lives, not
  a test change.

## Purity note

Learning-side only. No signs are added to the world; the goal, the legend
and the step history are still NOT given in any spec; no memory content is
hand-written; C is not weakened; the exam is not practised. The mind simply
lives more of its own life before it writes its notes — including the
deaths and dead ends a winning path skips. Whether those extra lived events
become true notes, and whether the notes then help B, remains the mind's
own work and the exam's own verdict.

## Expected cost

About +500–900 calls per life over the old rule (up to 16 extra learning
episodes: 4 levels × up to 4 extra attempts). Still one full life per
Pacific day.

## Proof (both run 2026-12-03, before any launch)

1. **Book rig** (`test_gemini_vnext2_notebook.py`, venv python): FULL PASS —
   the whole book executed end to end with the oracle transport, no cell
   errors; memory crossed, Arm A 3/3, Arm B 9/9, ablation valid, L5
   learned, audit/ladder/check-plays/export all asserted, no keys in log
   or zip. (Oracle = plumbing proof only, never a result.)
2. **Targeted stub check** (patched `phase_learn` vs the unpatched one,
   FakeMind oracle — it wins every level on attempt 1):
   - Old rule: 1 episode per level, 4 total — learning stopped at the
     first win everywhere.
   - New rule: 5 episodes per level (attempts 1–5), 20 total, all 20 in
     learning_logs.json — attempts 2–5 logged after the attempt-1 win on
     every level. The new behaviour is the patched loop itself, run
     directly, not inferred.

Book: `AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb` — 46 cells,
190,727 bytes. Build markers assert the new loop is in the embed and the
old `and not won` condition is gone.
