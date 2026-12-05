# Round 2 build spec — probe must be won, exam must always run
Prepared 2026-11-24 ~13:00 PKT, from the saved files of the improved life
(run launched 2026-11-24 ~10:00 AM PKT, ended on spent budget the same day).
Status: SPEC ONLY. Nothing is built. The one-page Round 2 plan is already with
Umer for his yes (research chat, 2026-11-24 ~12:36 PKT). This spec is the
verified groundwork behind that plan, so his yes can be built at once.

## What the files prove (all paths under ~/workspace/research/memory-migration/)
- Run dir: kaggle_runs/kaggle_run_improved_2026-11-24/
- run_summary.json / checks.json: probe failed all 6 tries. Try 1 lost (-75),
  try 4 lost (-80), try 6 lost (-70). Try 2 and try 5 died in the smoke test on
  the SAME slip. Try 3 died on a syntax error (line 81).
- The slip, word for word: shell_try2.py line 34
  `self.position = parsed.get("player")` and shell_try5.py line 38
  `self.position = parsed.get("player", (0, 0))`.
- Why it is a slip: agents.py `_parse_grid` returns a TUPLE `(grid, pos)`
  (`return grid, pos`), and the correct use everywhere else is
  `grid, pos = _parse_grid(obs)`. The mind treated the tuple as a dict.
- practice.json: V1 bar 140 (L4 96, L6 41, P1 78, P2 timed out -75).
  Gen 1 total -189 (won only L4, 43; died L6 -84, P1 -60, P2 -88).
  Gen 2 total -245 — died on ALL FOUR levels, including L4 in 5 steps (-55).
  The redesign broke the one level gen 1 had won.
- Practice levels (groq_life/improve.py): P1 hides the shield orb behind a
  door, then a full ember band. P2 needs a portal and a gem-sealed exit.
  V1 itself timed out on P2 (59 loops). The practice set had no easy first
  win except L4 — that is why the marks taught almost nothing.
- usage_pool.json: pool spent in full — 1,902,876 tokens, 870 calls, all 10
  doors at the ~190,000 cap. CORRECTION to the status message: it was 870
  calls, not 970. (api_calls.jsonl logs 874 calls, which agrees with 870.)
- No probe step record was saved (no probe-log file in the run dir), and no
  per-phase token log exists, so today's spend cannot be split by phase from
  the files. Round 2 must log tokens per phase.
- Resume state is safe: learning, 10 notes + 15 facts, audit (8 PROVED /
  2 GUESSED), Arm A 3/3, migration PASS (25 entries) are all saved.
  shell_v2.py on file is gen 1, the best. Nothing is re-learned or re-paid.

## The mechanism the plan did not name (verified in code)
agi_brick_groq.py, phase_shell: after each try the mind gets ONE complaint —
only the immediately previous try's failure (`complaint = ...` is overwritten
every attempt). Try 2's tuple crash was shown to try 3 only. Try 3 died on
syntax, try 4 lost the probe — and by try 5 the tuple lesson was gone, so the
mind made the same slip again. And a lost probe's complaint carries only the
score ("did not finish it within 80 steps (score -75). Design a better
body.") — no step record, no loops, nowhere it wandered. The mind never saw
its own play. That is the exact gap fix 1 must close.
NOTE on purity: the fix is NOT to hand the mind the correct unpacking line —
that would be handing it our code. The fix is to show it its OWN failures and
its OWN play, which it earned by living.

## Round 2 changes (plan's 5, plus 2 found in this check)
1. Probe play is shown: after a lost probe, the next try gets the full step
   record of its own probe game (actions + world answers), not just the score.
2. ALL past failures travel with every try: the full failure list (every
   crash line, every syntax error, every probe score) is in every new prompt,
   not just the last try's. (NEW — this is what stops the try-2/try-5 repeat.)
3. Edit, don't rewrite: each redesign starts from the mind's OWN best shell
   code and edits it. Gen 2 proved a fresh rewrite can break the one win.
4. Practice ladder, easy to hard: plain key-door first, then fire, then
   portal, then gem. V1's own P2 timeout proves the old set started too hard.
5. Probe tries 6 to 12. The final best shell re-takes the probe before the exam.
6. Money split, fixed BEFORE the run, logged per phase (NEW — missing today):
   the exam's share is locked first and practice can never touch it. The exam
   always runs. Check plays run only from what is left of the reserve after
   the main exam — they are token-capped, not a fixed 2 extra rounds.
7. Purity unchanged: same frozen mind, V2 writes itself, no goal / legend /
   history, no V1 code, no practice on exam levels, empty-memory arm runs.

## Budget arithmetic (measured unit, proposed split)
- Measured: one game step costs ~1,500 tokens (step calls 932,389 / 615;
  step2 calls 343,347 / 242). One shell-writing call ~5,500 tokens (38,251 / 7).
- A timed-out 80-step game costs ~120,000 tokens. Three lost probes today
  cost roughly that each. This is why 12 full-length probe tries + a 4-level
  practice league + a 9-game exam + 18 check-play games cannot all fit in
  one 1.9M-token day at full length — the split must cap each part, and the
  check plays must shrink first if the reserve runs low.
- Proposed split for the resume run (fresh 1.9M pool after the 5 AM reset;
  learning / memory / Arm A already saved, so not re-paid): probe phase
  capped, practice capped, exam reserve locked first, check plays only from
  leftover reserve. Exact caps to be set when the notebook is built, from
  the unit cost above — not guessed.

## What happens on Umer's yes
Build the Round 2 notebook (improve.py v2 + phase_shell patch) on Kaggle,
private, keys inside, visual board and divided sections kept. Stub-test it
here first, as always. Resume THIS life from Phase 5 — no re-learning.
Run tomorrow on the fresh pool.
