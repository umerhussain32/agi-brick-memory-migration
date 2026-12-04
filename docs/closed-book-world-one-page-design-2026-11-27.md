# Closed-Book World — One-Page Design (for the Kaggle run Umer ordered 2026-11-27)

Date: 27 Nov 2026, 17:53 PKT. Status: DRAFT DESIGN + world code built and stub-tested here.
Nothing is on Kaggle yet. The build + push + launch are the next steps.

## Why a new world, in plain words
The improved Gemini life finished today (27 Nov): memory crossed YES (9 notes + 13 facts),
A 3/3, B 3/3, C 3/3, D 2/3. B never beat C in any of the three readings.
Umer's own words today: "this mind is too smart that it can play our simple game
without any memory." He is right. Arm C has NO memory and still won 3/3 twice.
The game talks back during the exam — "warm-proof", "absorbs the ember heat",
"sealed by a gem-shaped lock" — so a smart mind re-learns the rules live, in 80 steps,
and needs no memory. The test became too easy. The idea is not wrong; the world is.

## The change: two ways the world talks
Same levels (L1–L6), same layouts, same hidden rules, same mind. Only the words change.

**1. Learning + practice ladder = "signs" mode.** The world talks as before, PLUS one
new sign: standing next to embers, the mind hears
"You feel strong heat from the floor ahead. Bare skin would burn."
So the truth is knowable WITHOUT dying. A careful mind can write the true note
("embers burn; the shield protects") without ever dying. A careless mind can still
die and learn the hard way. Both are the mind's own learning.

**2. Exam + check plays = "silent" mode.** The world only acts. No rule words at all:
- door opens: "The door opens." (no key colour named)
- door locked: "The door is locked."
- shield picked up: "You picked up a shield orb." (no "warm-proof")
- embers with shield: "You move."
- embers without shield: "You die." (no cause given)
- exit sealed: "The exit does not open." (no "gem-shaped lock")
- portal: "You move." (the grid itself shows the new place)
B and C face the SAME silence. The only difference between them is the memory they
carried in. If B wins and C loses, it is because of memory. Clean proof.

## Umer's rules, kept word for word
- **Signs, not a script.** Nothing forces the mind to die in learning. No lesson is planted.
- **Learning must make the truth knowable.** Every rule the exam can kill with must be
  learnable in learning — by a sign, or by a cheap death there (learning has tries;
  the exam has one try per level, and death ends that level).
- **The exam is silent but identical for B and C.** If the mind saw the signs, wrote no
  note, and dies in the exam, that is a FAIR loss — it was told, and it did not remember.
- **The purity line stands.** Same mind in V1 and V2. No goal, no map, no rules handed
  over. V2 writes itself. Arm C (empty memory) always runs. No practice on the exam
  levels. Every run is reported, win or lose.

## What stays the same
- Phases 1–7 of the improved life, unchanged: learn L1, L2, L3, L5; notes + audit;
  Arm A; migration; shell with 12 tries + probe record; ladder Q1–Q4 (signs mode —
  it is practice, not the exam, so the signs stay there); exam arms B/C/D; check
  plays; final score. Caps in calls as before (shell 400, ladder 600), exam reserve kept.
- The ladder stays in signs mode on purpose: the ladder improves the SHELL (shared by
  B and C alike), not the memory. Only the exam goes silent, because the exam is what
  measures memory.

## The count restarts — honestly
A new world means the B-beats-C count starts again from 0/0. The 9 simple-world
lives stay as the finished record (crossing 9/9; B 15 wins of 27; C 14 of 27;
B beats C YES 3 / NO 6). Nothing is mixed into the new count.

## What would prove it, and what would not
- If B beats C again and again in the silent exam, memory is proved to help.
- If B and C die or tie the same way, memory still is not the cause — or the signs
  never reached the notes. That is a real finding too, not a failure to hide.

## Code built here (not yet in any notebook)
- `~/workspace/research/memory-migration/gridworld_closedbook.py` — a copy of
  `gridworld.py` with a `mode` ("signs" / "silent"). LEVELS and RULESET are
  byte-identical to the old world (checked). The old file is untouched.
- Stub test `/tmp/test_closedbook.py` — ALL CHECKS PASSED 27 Nov 2026:
  heat sign appears next to embers in signs mode; silent mode leaks no rule word;
  silent death says only "You die."; a shielded silent crossing still wins;
  silent door says only "The door opens."; silent sealed exit says only
  "The exit does not open."

## What happens next (build, then launch)
1. Build a new Kaggle notebook from the improved builder, with `gridworld_closedbook.py`
   swapped in for `gridworld.py`, and the phase runner told: signs mode for Phases 1,
   2, 2b, 3, 5, 5b; silent mode for Phase 6 and 6g. Placeholder keys only.
2. Stub-test the notebook end to end here first (no model calls), exactly as the
   improved book was tested.
3. Push to a FRESH private Kaggle kernel ("AGI Brick Gemini Closed-Book Life").
   Filled copy only on Umer's explicit order for that copy, as always. Keys never zipped.
4. Launch after the quota reset, with a 30-minute watcher, and report the simple score
   the moment it lands.

## Timing — the honest part (checked 27 Nov 2026)
Today's improved life already spent **1,884 calls** across the 9 Gemini keys, and the
free tier is 500 calls/day/project, resetting at **1:00 PM PKT**. Today's pool is spent.
A fresh life launched tonight (Fri 27 Nov evening) would stop cleanly on quota.
**Build tonight; launch after the Sat 28 Nov 1:00 PM PKT reset.** Also: if Umer's own
interactive run (his Life 10) is still going in his browser, stop it first — two runs
on the same keys crawl on the same per-minute limit, as warned this morning.
A closed-book life costs about the same as today's: ~1,884 calls, ~1.2M tokens.

## The one question left (not decided — Umer's call, not mine)
The assistant's earlier idea of a gate code (a code shown only in learning, asked for
in the exam) was NOT picked by Umer — he picked the fire + signs version. The gate
code stays an option for later, not part of this build.
