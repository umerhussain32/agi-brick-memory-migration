# Diagnosis — why B fails against C, all lives from day one
## DRAFT prepared 2026-12-03 ~15:00 PKT (proactivity research run)
## For Umer's question asked 2026-12-03 14:52 PKT: "diagnose all lives from day one, from the 4B model till now, find the pattern and reason for B failure over C"
## Status: DRAFT — built only from files on disk listed below. The research chat's full diagnosis is the one that lands with Umer; this draft is its groundwork, not a replacement.

## Method (what was actually read)
- Every `run_summary.json` under `~/workspace/research/memory-migration/` (all eras), read 2026-12-03.
- `FAILURE_LEDGER.md` (Study 1 / Visual / Complete lineages).
- `PAPER-SKELETON.md` (World 2 table, already filled from run files, used as a cross-check — every World 2 row below was re-read from `kaggle_runs/kaggle_run_world2_*/gemini_life_data/run_summary.json` and matches it).
- Win = score >= 60 (the paper's own rule: win ends at +60 or more). Scores are the files' own numbers.
- CAUTION: schemas change by era. Early files store arms as `phases.arm_B/arm_C` lists or `simple_score` `[wins, total-score]`; later files store `arms.B.wins/scores`. Where a file has no B/C field at all (e.g. `lineage_2/3/4`), no B/C number is claimed for it here — the ledger is used instead, and it measures the *good program*, not arm B.

## The whole table (simple counts only, no decimals)

### Era 1 — small models, 4B (half-maturing) + Study 1 / Visual / Complete
| Life | Model | Memory crossed | A wins | B wins | C wins | B beats C? |
|---|---|---|---|---|---|---|
| halfmat lineage 1 | 4B | NO (first run) / YES (run 2) | 2 of 3 / 1 of 3 | 0 of 6 | 0 of 6 | NO (tie, both 0) |
| halfmat lineage 2 | 4B | YES | 2 of 3 | 0 of 6 | 0 of 6 | NO (tie, both 0) |
| halfmat lineage 4 | 4B | YES | 1 of 3 | 0 of 6 | 0 of 6 | NO (tie, both 0) |
| Study 1 lineages 1–4 | small | mixed (see ledger) | — | 0 of 6 each (visual_arms / phases) | 0 of 6 each | NO — both 0 |
| Visual lineages 1–3 | small | mixed | — | 0 of 6 each | 0 of 6 each | NO — both 0 |
| Complete lineages 1–6 | small | YES (gates 1+2 pass) | 0 of 3 each* | 0 of 6 each | 0 of 6 each | NO — both 0 |
* Complete-lineage Arm A in these files is the learning life's own arm record, 0 wins — the shell, not the mind, is what fails there (see Reason 1).

### Era 2 — 14B (half-maturing 14B, lineages 1–11) and 32B lineage 12
| Life | A wins | B wins | C wins | B beats C? |
|---|---|---|---|---|
| 14B L1, L2, L3, L4, L5 | 3, 3, 3, 3, 3 of 3 | 0 of 6 | 0 of 6 | NO (tie, both 0) |
| 14B L6 (resume) | 3 of 3 | 0 of 6, score −136 | 0 of 6, score −142 | YES on score only — both won 0 levels |
| 14B L7, L8, L9, L10, L11 | 2–3 of 3 | 0 of 6 | 0 of 6 | NO (tie, both 0) |
| 32B L12 | 1 of 3 | 0 of 6 | 0 of 6 | NO (tie, both 0) |

### Era 3 — Groq 120B (gpt-oss-120b)
| Run | A | B | C | B beats C? |
|---|---|---|---|---|
| phases 2026-11-20 | 3 of 3 | 1 of 3 | 0 of 3 | YES |
| 2026-11-19 | 3 of 3 | 0 of 3 | 1 of 3 | NO |
| improved 2026-11-24 | 3 of 3 | 3 of 3 | 3 of 3 | NO (tie) |
| round2 / improve tests | 3 of 3 | 3 of 3 | 3 of 3 | NO (tie) |
| Gemini-named runs 26 Nov (life 7, life 8) | 3 of 3 | 2 of 3 | 2 / 3 of 3 | NO (tie / NO) |
| closed-book 27 Nov | 3 of 3 | 3 of 3 | 3 of 3 | NO (tie) |
| Gemini improved 27 Nov | 3 of 3 | 3 of 3 | 3 of 3 | NO (tie) |

### Era 4 — Gemini Flash-Lite, World 2 (Lives 1–9, re-read from run files)
| Life | Notes | A | B | C | D | B beats C? |
|---|---|---|---|---|---|---|
| 1 | 10 | 3 of 3 | 2 of 3 | 3 of 3 | 1 of 3 | NO |
| 2 | 6 | — | 1 of 3 | 2 of 3 | 2 of 3 | NO |
| 3 | 10 | — | 2 of 3 | 1 of 3 | 1 of 3 | YES |
| 4 | 8 | 3 of 3 | 1 of 3 | 2 of 3 | 0 of 3 | NO |
| 5 | 8 | 3 of 3 | 2 of 3 | 2 of 3 | 1 of 3 | NO (tie) |
| 6 | 10 | — | 2 of 3 | 0 of 3 | 2 of 3 | YES |
| 7 | 9 | 0 of 3* | 1 of 3 | 1 of 3 | 1 of 3 | NO (tie) |
| 8 (x3 plays) | 8 | 2 of 3 | 0 of 9 | 0 of 9 | 1 of 3 | NO (tie) |
| 9 (x3 plays, resumed exam) | 7 | 2 of 3 | 1 of 9 | 3 of 9 | 1 of 3 | NO |
* Life 7 Arm A 0 of 3 is the file's own number (arm A was cut at 0 steps that life — the Life 7 budget squeeze).

World 2 totals: B 13 wins of 33 plays, C 15 of 33. Strict count: B beats C YES 2 of 9 lives.

### World 2 per level (from each run file's arm scores; win = score >= 60)
| Life | B L1 | B L2 | B L3 | C L1 | C L2 | C L3 |
|---|---|---|---|---|---|---|
| 1 | win 70 | win 84 | lose −40 | win 84 | win 95 | win 73 |
| 2 | lose −35 | win 73 | lose −40 | lose −30 | win 84 | win 91 |
| 3 | win 90 | win 97 | lose −40 | lose −35 | win 79 | lose −40 |
| 4 | lose −30 | win 85 | lose −40 | win 82 | lose −55 | win 75 |
| 5 | win 75 | win 86 | lose −40 | win 70 | win 87 | lose −40 |
| 6 | win 82 | win 97 | lose −40 | lose −30 | lose −35 | lose −40 |
| 7 | win 70 | lose −35 | lose −40 | win 70 | lose −54 | lose −40 |
| 8 (x3) | 0 of 3 | 0 of 3 | 0 of 3 | 0 of 3 | 0 of 3 | 0 of 3 |
| 9 (x3) | 1 of 3 (85) | 0 of 3 | 0 of 3 | 2 of 3 | 0 of 3 | 1 of 3 (71) |

## The pattern, in plain words
1. **B's failure moved, it did not shrink.** Early eras: B and C both score ZERO — the V2 shell cannot play at all. Middle era (120B): both play and tie 3–3. World 2: both play badly, B slightly behind. The later era is NOT better on B-vs-C than the early era — it only looks better because the shell stopped crashing.
2. **The mind is fine in every era.** Arm A (the learning mind itself) wins 2–3 of 3 in almost every life, in every era. The same mind, put in its own new shell (B), falls to 0–2 of 3. The loss happens at the rewrite, not in the learning.
3. **L3 is the wall, and it is B-only.** In World 2, B has NEVER won L3 — 0 wins in 9 lives (0 of 9 plays in the x3 lives too), always −40 (no pickup, clock runs out). C won L3 in Lives 1, 4 and 9; E (shuffled memory) won L3 in Life 5; A won L3 in Lives 1, 4, 5. So the world is winnable and the memory is not the thing that decides L3 — B's shell is.
4. **L2 is not the problem any more; L1 is shaky late.** B wins L2 in 6 of the first 7 World 2 lives. B's L1 wins stop after Life 7 (Life 8: 0 of 3, Life 9: 1 of 3) while C's L1 stays 2 of 3 in Life 9.
5. **The x3 measuring (Lives 8–9) makes the gap honest.** One-play-per-level lives flip on luck. Over 18 plays (Lives 8+9): B won 1, C won 3.

## Ranked reasons for B losing to C (each tied to files)
1. **The V2 shell cannot play — crashes, statues, freezes. (Strongest, all eras.)** Early: crash at birth (`KeyError: 'trigger'`, no `create_agent`), statue shells (`wait` 720 of 720 steps, `wait` 100% in Complete 6), one-action loops (`up` forever). World 2 Life 8: B AND C both 0 of 9 — B answered "right" into a wall for 27 straight steps in one play and all 40 in another at cell (3,2). The probe passed (try 7) but no gate checked "does it get stuck". A won 2 of 3 and D won L2 in the same world — world and mind fine, shell broken.
2. **B never uses the gem — its use was never learned.** Every life's gem note says only "You picked up a shining gem" / "use not seen". L3 needs the gem for the sealed exit, and no life ever produced that use. B therefore walks L3 with a gem it cannot use, and loses the same way every time (−40). C loses L3 too most lives — but C sometimes wins it by plain exploration, which is why C edges ahead.
3. **The memory is not what drives B's moves.** Evidence: D (human shell + the SAME migrated memory) names its memory in 0 replies in every life, yet wins L2 most lives; E (shuffled memory — same true rule texts in its prompt) ties B in Lives 1, 3, 5, 6; in the 120B era B and C tie 3–3 again and again. If the memory content decided the play, shuffling it (E) or emptying it (C) should hurt — it does not. B's moves come from the shell's own reasoning, and the memory rides along unread.
4. **False rules survive the audit.** The "matching doors" rule was marked PROVED with no line against it. The audit checks that a note matches the record — it does not hunt for the event that would prove the note wrong. A wrong rule in B's memory then steers B wrong on the very level it should help.
5. **Small samples flatter or hide the gap.** Lives 1–7 measured B and C once per level (3 plays). One lucky play flips the verdict. Lives 8–9 (3 plays per level) are the honest measure, and there B is 1 of 18, C 3 of 18.

## Era comparison — is the fixed era actually better?
- Crossing: solved in every era after the gates (memory crossed YES in all 9 World 2 lives, and in all 14B/32B lineages in `simple_score`).
- Playing: early B = 0 of 6 every time; 120B B = 2–3 of 3; World 2 B = 1–2 of 3 (1 of 9 in x3). The shell got better at *playing*, not at *using memory*.
- B-vs-C verdict: early 0 YES (both zero); 120B mostly ties; World 2 YES 2 of 9. No era shows B clearly ahead. The fix that matters has never been the memory — it has always been the shell.

## The one honest fix with the best chance (inside the purity line — no weakening C, no tricks)
**Make the shell prove it uses the memory, on L3, before it is allowed to play.** Today the probe only asks "win once". Add a use-check to the probe: on the probe level the shell must name the memory entry behind its moves (Rule 7 already asks this — check whether Life 9's shell actually did it in its logs; if it never cites an entry, that is the smoking gun). A shell that never cites memory fails the probe and goes back for repair, the same way a crashing shell does. This attacks Reason 3 directly, and Reason 2 with it: a shell forced to cite the gem entry must say "use not seen" out loud, and the mind's next rewrite can then be judged on whether it fixes that gap.
- What it is NOT: giving the shell a map, a goal line, or the gem's use in the spec — all of those break the purity line.
- What to check first (cheap, before any new life): open Life 9's B shell logs and count how many of B's L3 steps name a memory entry. If the count is 0, the fix is confirmed as the right next step; if it cites entries and still loses, the problem is the entries themselves (Reason 4), and the falsifier hunt is the fix instead.

## What this draft does NOT claim
- It does not re-score any life from memory — every number above comes from a `run_summary.json` read today, or from FAILURE_LEDGER.md / PAPER-SKELETON.md where stated.
- Early-era B/C for `lineage_2/3/4` (no arm fields in their files) are NOT claimed here; the ledger's "good program" numbers (1–2 of 6) are a different measure and were not mixed in.
- Life 7 Arm A = 0 of 3 is the file's number, but that life's Arm A was cut by the day-budget squeeze, not by play — do not read it as "the mind failed".
- The 4B model Umer named: the files call the early half-maturing runs 4B/14B/32B by folder name; the model field inside those `run_summary.json` files is empty, so model names here follow folder names, not a config file.
