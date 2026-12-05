# Probe-fix spec — ready if Umer picks "fix the probe first, then Life 5"

Prepared 2026-11-30 evening (PKT) from the resumed Life 4 files in
`~/workspace/research/memory-migration/kaggle_runs/kaggle_run_world2_vnext4_resumed_2026-11-30/gemini_life_data/`
(run_summary.json, checks2.json, practice2.json, shell_r2_try*.py, shell_lgen*.py, shell_v2.py, agi_brick_groq.py).
Plain words. Nothing here gives away any hidden world rule. Nothing launches until Umer picks option 1.

## What the probe actually did (10 tries, resumed Life 4)

- Try 1 — CRASH at smoke stage: `AttributeError: 'tuple' object has no attribute 'get'`,
  `shell_r2_try1.py` line 17: `current_pos = parsed.get("agent", (0, 0))`.
  `_parse_grid(obs)` returns a TUPLE `(grid, pos)` — see `agi_brick_groq.py` lines 228, 232, 600:
  `_, pos = _parse_grid(obs)` / `grid, pos = _parse_grid(obs)`.
  The shell spec (SHELL_SPEC) says `_parse_grid` "takes the WHOLE obs dict, not the grid text"
  but never says what it RETURNS. The mind guessed a dict.
- Tries 2–3 — REJECTED at the static check, before any play: "banned reference to the world
  or its hidden rules". The cause is one ordinary word in the shell's own prompt text:
  try 2 line 50 "navigating a gridworld", try 3 line 54 "autonomous gridworld agent".
  `shell_static` in `agi_brick_groq.py` rejects any source containing the substring
  "gridworld" (also "RULESET", "NAIVE_RULES"). The mind did not name a hidden rule —
  it used the word "gridworld" in plain English inside its prompt string.
- Tries 4–10 — played the full 40 steps and lost: −35, −35, −35, −35, −35, −30, −30.
  No crash, no rejection — the shell just could not win L1 in 40 steps.
- Ladder: gen 1 −150, gen 2 −12, gen 3 97 (best), gen 4 −195 (worst, last).
  Bar was 193. Best body 97, still far below the bar.
- Loops are the visible problem in the ladder: even the best gen 3 had 33 loops on Q1
  and 18 on Q4 (both lost, −35). Gen 1–4 loop counts per level were mostly 10–35.
  Only Q3 was won cleanly (gen 2 and gen 3, 93 points, 0 loops).

## The three fixes (only these — the book changes, not the world or the exam)

1. **Say the return shape in the spec.** Add one line to SHELL_SPEC:
   "`_parse_grid(obs)` returns a tuple `(grid_text, agent_pos)` — unpack it
   (`grid, pos = _parse_grid(obs)`), never call `.get()` on it."
   This is a form/interface fact, not a world rule.
2. **Say the banned strings in the spec.** Add one line to SHELL_SPEC:
   "Never write the words `gridworld`, `RULESET` or `NAIVE_RULES` anywhere in your file —
   not in code, not in comments, not in your prompt text. The checker rejects the file
   for those words alone."
   The spec today says only "No gridworld import" — the mind read that as "don't import it"
   and still wrote the word in its prompt. Naming the forbidden strings is a form check.
3. **Add a no-going-back rule to the spec.** Add one line to SHELL_SPEC:
   "Keep a visited set of cells you have stood on. Do not step straight back to the cell
   you just came from unless no other move is possible. If you visit the same cell three
   times, change direction."
   This is a general way to walk, not a hidden world rule. It attacks the measured loop
   counts (10–35 per level) directly.

## One correction to the message Umer already got

The message sent at 14:56 PKT today listed "keep the best ladder body instead of the
last one" as a fix still needed. That one is ALREADY done in this resume:
`run_summary.json` → `probe2_final.shell` is "ladder generation 3" — the best gen (97),
not the last gen 4 (−195). So the exam already ran on the best body. Do NOT present
best-body selection as a new fix; the remaining fixes are the three above.

## Cost note (verified, not guessed)

The crash (try 1) and the two rejections (tries 2–3) were caught at the smoke/static
stage — cheap, no 40-step play. The expensive part is tries 4–10: seven full 40-step
plays that all lost. Fixes 1 and 2 stop the cheap failures from eating tries; fix 3
is the only one that can stop the expensive losing plays. Even with all three, the
probe can still fail — the ladder best was 97 against a bar of 193, so the shell
itself is still weak, not just tripping over itself.

## What happens if Umer picks option 1

Apply the three spec lines to the VNext2 book, rig-test the book (same rig as the
resume book), then launch Life 5 at 13:05 PKT on the next day after the 13:00 PKT
reset. If he picks option 2 (run unchanged) or option 3 (build the library),
this spec is not used.
