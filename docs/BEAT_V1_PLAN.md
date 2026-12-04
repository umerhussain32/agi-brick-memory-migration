# Beat V1 — one-page plan (needs Umer's yes before any run)

## Where V2 stands now (checked 2026-11-15, real files)

- Arm A (V1 + own memory): 3/3, scores 97 + 97 + 63 = **257**. Steps: 13 / 8 / 42.
- Arm B (V2 + crossed memory): 2/3, scores 51 + 93 − 80 = **64**. Steps: 59 / 12 / 80.
- "Better than V1" means: **B wins 3/3 AND B total score > 257.** Win = +100, each step = −1, pickup = +5. So V2 must win all levels AND walk short paths.

## The 3 gaps (all checked in code, not guessed)

1. **One false note.** V1's gem note says "gem = bonus only, does not affect the exit." It is wrong — the gem unseals the exit. V1 never learned the truth: its L3 path picked the gem up on the way, so it never met a sealed exit. V2 believed the note, took 0 pickups in L3, ran out of 80 steps.
2. **Slow body.** V2's own shell (shell_v2.py) asks the mind for every step, and its prompt has: no goal line, no symbol legend, no "around you" list, no visited/unvisited map. V1's prompt (agents.py LLMAgent + memory_agent.py store) has all of that, plus death cells and hard facts. That is why L1 took V2 59 steps and V1 only 13.
3. **Almost no practice.** V2 got 4 tries and 1 probe level, then went straight to the exam. It never saw its own slow scores and never got a chance to fix them.

## The pure fixes (nothing handed to the mind)

- **Fix 1 — Truer learning life.** Add learning levels where the gem is NOT on the main path and the exit is sealed. V1 must meet the sealed exit itself and earn the true gem rule by living. We give no rule — the world teaches it.
- **Fix 2 — The mind audits its own notes.** Before migration, one extra call: for each note, the mind must name its proof from its own evidence. Notes with no proof get marked "guess" in its own words. V2 then treats a guess as "try it and see," not as law. We do not touch any note.
- **Fix 3 — Practice league for V2.** After V2 writes its shell, it plays many NEW practice levels (same hidden rules, not the exam levels). It sees its own scores and step counts, then may rewrite its shell, up to 3 practice rounds. The exam levels stay unseen. If it invents a path planner or a map in practice, that is its own work.
- **Fix 4 — Generations if needed.** If V2 still loses, V2 lives its own life, writes its own new notes, and writes V3. Repeat. V1 had weeks of our hand-tuning; one rewrite beating it was always the hard version of the test.

## How to make the mind DESIGN better (added 2026-11-15, Umer's question)

Truth first: no prompt can force a perfect first design. What works is giving the designer better material and real test results. The loop:

1. **Plan in words before code.** First call: from its OWN life record, the mind lists what hurt when it played (losing track of visited cells, pacing, deaths) and what its new body must therefore do. Second call: it writes code from its own plan. We give no list — the list comes from its life.
2. **Score every try with numbers, not just win/lose.** Each test tells it: score, steps used, cells visited twice (loops), and the crash file+line if it crashed. "Won, 60" teaches little. "Won, but 59 steps and 31 loops" teaches exactly what to fix.
3. **More tries.** 4 tries → 10 tries. Each redesign sees the last try's full step log (where the body actually walked).
4. **Self-check before the exam.** The mind checks its final shell against its own plan, item by item: "show the code line that does each thing." Missing items must be fixed or the shell does not pass.
5. **Keep it simple.** One process rule: no part that does not help play (this run's shell carried a dummy value-cache and a rationale log — dead weight that also caused a crash).

This loop IS the practice from Fix 3, seen from the designer's side: memory tells it what the world is; test results tell it what its body does wrong. Memory alone cannot do both.

## What we will NOT do (would break the brick)

- Show V2 the V1 code. Hand-fix the gem note. Give it a ready planner.
- Give B more exam steps than A. Change exam levels after seeing B play them.

## Cost and stop rule

- Same Groq pool (6 keys, gpt-oss-120b, weights frozen). Last life: 1,056 calls, ~1.76M tokens, ~2 days of free budget. Practice league adds roughly half a life more.
- Stop rule: if B reaches 3/3 but score ≤ A, that is a tie in wins — report it as such, then one more generation is Umer's choice. If practice rounds do not improve B's practice score at all, stop and report — do not burn budget on hope.

Status: PLAN ONLY. No code changed, nothing launched. Awaiting Umer's yes.

---

## Update presented to Umer 2026-11-24 (after the Nov 19 life: B 0/3, probe failed 6/6)

Added on top of the plan above:
- **Keep only the better one.** A new shell stays only if its practice marks beat the best so far. The line cannot go backwards.
- **Generations with a bar and a cap.** V2 -> V3 -> V4... V1 plays the same practice levels once; its total is the bar. Generations stop when the line's practice marks pass V1's bar, or after 5 generations (fixed before the run starts).
- **The mind leads the loop.** The mind asks for its own marks, decides when to write a new version, and says when it is ready for the exam. Our code only runs the games it asks for, and saves.
- **Practice comes before the entry test.** The Nov 19 life failed because the shell met the exam cold (probe 0/6, all exam games timed out). Practice reports carry score, steps, loops (cells visited twice), and the crash file+line.
- **Exam check plays.** The exam runs once for the official score (same 3 levels, same arms, same ablation — comparable with lives 1-3), then the arms play the same levels 2 more times as a check. Every play is reported, so one lucky or unlucky game cannot flip the story (life 3 flipped B and C in a single game).
- **Cost (estimate):** pool is now 10 doors, ~1.9M tokens/day; a plain life is ~1M. This run may take up to ~2 days of the pool.
- Runs as a new private Kaggle notebook (keys inside, not run by the assistant), tested end-to-end here with the fake mind before delivery, as always.

Status: presented 2026-11-24. Awaiting Umer's build approval.

Status update 2026-11-24: APPROVED by Umer (09:34 PKT) and BUILT the same day. Delivered as the Kaggle kernel umerhussain3216/agi-brick-life-improved (private, keys inside, NOT run). One new file improve.py on top of the untouched base life; notebook keeps the visual board and the divided explained sections. Tested end-to-end here with the fake mind (run_improve_test.py - ALL CHECKS PASSED; plumbing only). Awaiting Umer's run + lineage.zip.
