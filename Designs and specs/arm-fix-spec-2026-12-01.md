# Arm fixes — 2026-12-01 (after Life 6)

Umer's order: "Fix all and then rerun life again." The flaws, from Life 6's
own files:

## What was wrong

1. **Arm A vanished quietly.** A played 47 steps, the phase was cut by a
   budget burst, `arm_a.json` is written only at the phase's very end, so
   nothing was saved — and the summary dropped A without a word. (Same
   flaw as Life 3's missing A. NOT caused by the L3 fixes.)
2. **Arm E's shuffle was too weak.** It rotated whole contents between
   entries, so every entry stayed a TRUE lesson under a wrong id. E kept
   reading all the real lessons and tied B in life after life. The tie
   never proved content doesn't matter — E never lost the content.
3. **The score cell read the wrong key** (`b_beats_c` instead of
   `B_beats_C`), so the book's own score print said NO even when the
   summary file said YES. (The summary file itself was always right.)

## The fixes (machinery only — world, exam, silence, clock, arms unchanged)

1. `phase_arm_a` (book patch): saves `arm_a.json` after EVERY level. On a
   budget cut it saves the levels played plus cut-marked entries
   (`score: None`, `crash: "cut: ..."`) for the rest and returns. The
   summary records `arm_a_cut` + `arm_a_levels_played`, and the score
   cell prints any missing arm and any cut LOUDLY.
2. `_shuffled_mem` v2: every field rotates on its OWN offset, so each
   entry mixes pieces from different entries — its rule no longer
   matches its own trigger or evidence; no entry stays internally true.
   Same entries, same fields, same total text. E is now a true
   wrong-content control.
3. Score cell reads `B_beats_C`.

The counted test (B vs C, same exam) is untouched — the strict count
continues (YES 2 of 6). E's change makes the CONTROL honest; it does not
change what B and C face.

## What is NOT fixed, honestly

- **L3's knowledge gap.** The gem's use is still learned only if the
  mind's own learning produces it. Learning has never once shown a
  sealed exit (V1 gets the gem first), so the note can only say
  "use not seen". Handing the mind the gem rule would break the brick.
  The L3 spec lines (notes-use rule, sweep, refusal-naming) stay as the
  only levers, and they stay in for Life 7.
- **Life-to-life variance.** One life is one draw of a new shell. The
  count, not any single life, is the evidence.

## Addendum — Life 7's lesson (same evening)

Life 7 was launched the same Pacific day as Life 6. That was the break:
Google's caps are per project per day across ALL lives, but the launch
was justified on Life 7's own fresh per-run counts. Result, from Life
7's files: 1,025 of 2,407 logged calls were 429 rate-limit hits; four
doors sat nearly dead (32–58 calls) while others carried 200+; L5 was
never learned (memory crossed thinner, 18 entries vs Life 6's 23); Arm
A was cut at 0 levels. B's fall to 1/3 was NOT a code break — the fix
diff touches only Arm A, Arm E, and reporting; B's path (spec, notes,
migration, arms) is byte-identical. B played a new shell with a
thinner, budget-squeezed memory.

Fixes now in:
- Launch discipline: ONE full life per Pacific day, with
  check_day_spend.py stating the day's combined spend before any push.
  Written into AGENTS.md.
- phase_arm_a v3 + phase_learn_plus: on a budget cut, wait 240s and
  retry ONCE before marking cut; unplayed learning levels are marked
  in learning_cut.json and in the summary, loudly.
- Rig + retry unit check pass on the rebuilt book.

## Addendum 2026-12-02 — exam repeats for the counted pair (Umer's order)

Umer asked how to engineer B winning "not with luck". Guaranteed wins
would be rigging (answers handed over, C weakened, exam practice,
re-rolls) - refused plainly. What engineering can do: remove luck from
the MEASURE. From Life 8, Arms B and C each play every exam level
3 times (wins of 9; B_beats_C compares the 9-play totals; the summary
stores per-play levels + wons and exam_repeats_bc = 3; the score cell
prints the per-level breakdown). A, D, E stay at 1 play per level.
World, silence, clock, levels unchanged - the same test, measured
sharper; the strict count continues under the sharper YES rule.
Rig updated (B wins == 9 on the oracle) and FULL PASS before the
2026-12-02 13:05 launch; the launcher's watcher text was updated to
the of-9 scoring.
