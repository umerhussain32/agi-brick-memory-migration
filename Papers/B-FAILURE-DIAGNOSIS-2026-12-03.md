# B-Failure Diagnosis — every life from day one to World 2 Life 9

Written 2026-12-03, on Umer's order. Every number below was read from the run files
(run_summary.json, arms.json, memory_v1.json, memory_v2.json, memory_visibility.json)
or from FAILURE_LEDGER.md / the daily logs, and is cited to its file. Simple counts
only — no decimal means, no average scores as results. Raw per-life scores are quoted
only as file facts.

**Arms:** A = V1 body + its own memory · B = model-written V2 shell + migrated memory ·
C = same V2 shell + EMPTY memory · D = human-written shell + migrated memory ·
E = same V2 shell + SHUFFLED memory (World 2 only).

---

## 1. THE FULL TABLE

### Era 0 — the pilot and the 13 ledger lineages (local Qwen2.5-Coder-7B, Nov 5–7)
Source: FAILURE_LEDGER.md (the consolidated record for this era) + the Nov 5 daily log.
These lives predate the A/B/C/D exam format: the "good program" column is a reference
program playing 6 levels with the memory; the self-written V2 is B's ancestor.

| Run | Date | Crossed | Notes kept | Self-V2 (B's ancestor) | Good program w/ migrated memory | Why V2 could not stand |
|---|---|---|---|---|---|---|
| Pilot (lineage 1 seed) | Nov 5 | n/a — memory written, rewrite begun | 10 notes written | never filed | — | Door rule corrupted at writing: notes claimed "r key → R door" and "b key → B door" from an observed "b key opens the R door" (pilot_logs_v2.json vs memory_v1.json, Nov 5 log) |
| Study 1, lineage 1 | Nov 5–6 | NO | 0 of 10 | 0 wins | 0 of 6 | crash at birth — KeyError 'trigger' |
| Study 1, lineage 2 | Nov 5–6 | NO | 0 of 8 | 0 wins | 2 of 6 | crash at birth — KeyError 'trigger' |
| Study 1, lineage 3 | Nov 5–6 | PARTIAL | 3 of 5 | 0 wins | 1 of 6 | plays, but answers invalid actions |
| Study 1, lineage 4 | Nov 5–6 | YES | 11 of 11 | 0 wins | 2 of 6 | crashes during play (6 of 6 levels) |
| Visual, lineage 1 | Nov 6 | NO | 0 of 4 | 0 wins | 0 of 6 | crash at birth — KeyError 'trigger' |
| Visual, lineage 2 | Nov 6 | YES | 8 of 8 | 0 wins | 1 of 6 | crash at birth — no create_agent |
| Visual, lineage 3 | Nov 6 | YES | 6 of 6 | 0 wins | 0 of 6 | crash at birth — KeyError 'trigger' |
| Complete 1 | Nov 7 | YES | 3 of 3 | 0 wins | 2 of 6 | statue — 'wait' 720 of 720 steps |
| Complete 2 | Nov 7 | YES | 4 of 4 | 0 wins | 2 of 6 | crash at birth; Gate 3 caught it, repairs not enough |
| Complete 3 | Nov 7 | YES | 5 of 5 | 0 wins | 2 of 6 | statue — 'up' 720 of 720 steps |
| Complete 4 | Nov 7 | YES | 4 of 4 | 0 wins | 2 of 6 | crashes in play — parser reads wall row as a number |
| Complete 5 | Nov 7 | YES | 4 of 4 | 0 wins | 2 of 6 | repair oscillation at Gate 3; never stood |
| Complete 6 | Nov 7 | YES | 6 of 6 | 0 wins | 1 of 6 | best candidate kept was a statue ('wait' 100%) |

**Era 0 totals:** self-V2 won **0 levels in 13 of 13 lineages**. Crossing failed by
dropping/emptying/reshaping in the early lineages and was solved by the gates from the
Complete series on (good program scored the same with migrated as with original notes
in all 4 checked Complete lineages). The bottleneck moved entirely to V2's playing.

### Era 1 — half-maturing standalone lineages (local Qwen, Nov 8–14)
Source: each folder's run_summary.json (simple_score). Exam = 3 levels. Probe = the
shell-acceptance probe of that era. These are standalone lineages, NOT part of the
World 1 / World 2 H1 series, and are kept out of the totals in §2.

| Run | Model | Crossed | A | B | C | D | Probe | B vs C |
|---|---|---|---|---|---|---|---|---|
| 7B lineage 1, first run | Qwen2.5-Coder-7B | NO (migration failed) | 2/3 | never played | never played | 0/3 | — | — |
| 7B lineage 1, run 2 | Qwen2.5-Coder-7B | YES | 1/3 | never played | never played | 0/3 | — | — |
| 7B lineage 2 | Qwen2.5-Coder-7B | YES | 2/3 | 0/3 | 0/3 | 0/3 | failed | tie (0–0) |
| 7B lineage 4 | Qwen2.5-Coder-7B | YES | 1/3 | 0/3 | 0/3 | 0/3 | failed | tie (0–0) |
| 14B lineage 1 | Qwen2.5-Coder-14B | YES | 3/3 | 0/3 | 0/3 | 1/3 | no probe in this version | tie (0–0) |
| 14B lineage 2 | 14B | YES | 3/3 | 0/3 | 0/3 | 1/3 | failed (wiring bug era) | tie (0–0) |
| 14B lineage 3 | 14B | YES | 3/3 | 0/3 | 0/3 | 1/3 | failed (wiring bug era) | tie (0–0) |
| 14B lineage 4 | 14B | YES | 3/3 | 0/3 | 0/3 | 1/3 | failed — first FAIR probe: 6 real tries, none passed | tie (0–0) |
| 14B lineage 5 | 14B | YES | 3/3 | 0/3 | 0/3 | 1/3 | failed, 6 tries | tie (0–0) |
| 14B lineage 6 | 14B | YES | 3/3 | 0/3 | 0/3 | 1/3 | failed | tie on wins (B total −136 vs C −142, both 0 wins; the file's wins-only flag reads True on score) |
| 14B lineage 7 | 14B | YES | 2/3 | 0/3 | 0/3 | 1/3 | failed | tie (0–0) |
| 14B lineage 8 | 14B | YES | 3/3 | 0/3 | 0/3 | 1/3 | failed | tie (0–0) |
| 14B lineage 9 | 14B | YES | 2/3 | 0/3 | 0/3 | 1/3 | failed | tie (0–0) |
| 14B lineage 10 | 14B | YES | 3/3 | never played | never played | 1/3 | never ran — all 6 shell tries died on one TypeError line in the shell's own first line of act() (verified from the filed shell_v2.py, Nov 11 log) | — |
| 14B lineage 11 | 14B | YES | 3/3 | never played | never played | 1/3 | failed | — |
| 32B lineage 12 | Qwen2.5-Coder-32B | YES (24/24 facts) | 1/3 | never played | never played | 0/3 | never ran — shells died on a _parse_grid TypeError | — |

**Era 1 totals:** B won **0 of 27 played levels** in the 14B series (SCOREBOARD_14B.md:
0 of 12 for lineages 1–4; the per-lineage files agree for 5–9) and 0 everywhere else.
A won 3/3 in most lives with the same memory. Crossing: YES in every 14B/32B lineage.

**Side instrument — memory-use micro-test (Nov 11, file: kaggle_runs/memory_use_test_results.json):**
lineage 9's shell, one decision point, memory varied (CORRECT / EMPTY / WRONG /
REWORDED / REAL): **all 30 trials identical** — 0 followed the true rule, 0 followed
the false rule, in every condition. Changing only the memory changed no action.
(Honest caveat recorded at the time: the chosen first move, bumping the door, is also
a cheap probe — the world itself then names the key. The test shows memory did not
steer that move; it does not prove memory never steers any move.)

### Era 2 — World 1 exam lives (exam = 3 levels, rich feedback in play)
Source: run_summary.json in each folder named. "Audit" exists only from the improved
design on; earlier lives have no audit field in memory_v1.json (checked — the field is
absent, not zero).

| Life | Date | Model | Crossed | A | B | C | D | B vs C | Audit | Probe |
|---|---|---|---|---|---|---|---|---|---|---|
| Life 1 | Nov 14–15 | Groq gpt-oss-120b (local run; groq_life/agi_brick_pool_data) | YES (10+10) | 3/3 | 2/3 | 1/3 | 0/3 | **B won** | no audit phase | passed try 4 |
| Life 3 | Nov 19 | Groq 120B (kaggle_run_2026-11-19) | YES (10+10) | 3/3 | 0/3 | 1/3 | 0/3 | C won | no audit phase | FAILED all 6 tries |
| Life 2 | Nov 20 | Groq 120B (kaggle_phases_run_2026-11-20) | YES (8+10) | 3/3 | 1/3 | 0/3 | 1/3 | **B won** | no audit phase | passed try 3 |
| Improved round 1 | Nov 24 | Groq 120B | YES (10+15) | 3/3 | — | — | — | EXAM NEVER RAN | 8 proved / 2 guessed of 10 | FAILED 6 tries |
| Improved round 2 | Nov 25 | Groq 120B | YES (10+15) | 2/3 | — | — | — | EXAM NEVER RAN | 10/10 proved | FAILED 7 tries |
| Life 4 (guarded plain) | Nov 26 | Groq 120B (kaggle_run_phases_2026-11-26) | YES (9+10) | 3/3 | 0/3 | 1/3 | 1/3 | C won | no audit phase | FAILED all 6 tries |
| Flash-Lite v2 | Nov 26 | Gemini 3.5 Flash-Lite | — | — | — | — | — | **UNFILED** — files never retrieved; Umer's pasted log reported A 3/3, B 3/3, C 1/3, probe try 3. Excluded from all totals. | — | — |
| Life v3 | Nov 26 | Gemini Flash-Lite (kaggle_run_gemini_2026-11-26) | YES (9+9) | 3/3 | 2/3 | 2/3 | 1/3 | tie | no memory_v1.json in folder | passed try 4 |
| Life 7 | Nov 26 | Gemini Flash-Lite (kaggle_run_gemini_life7) | YES (10+9) | 3/3 | 2/3 | 2/3 | 1/3 | tie | no audit field | passed try 3 |
| Life 8 | Nov 26 | Gemini Flash-Lite (kaggle_run_gemini_life8) | YES (9+9) | 3/3 | 2/3 | 3/3 | 2/3 | C won | no audit field | passed try 1 |
| Life 9 (improved) | Nov 27 | Gemini Flash-Lite (kaggle_run_gemini_improved) | YES (9+13) | 3/3 | 3/3 | 3/3 | 2/3 | tie | 9/9 PROVED | probe2 passed try 3 |
| Life 10 | Nov 27 | Gemini Flash-Lite | — | — | — | — | — | **UNFILED** — Umer's own interactive run, reported by him only (check plays B3–C1, B3–C2); files never received. Excluded from all totals. | — | — |
| Signs run | Nov 27 | Gemini Flash-Lite (kaggle_run_closedbook) | YES (10+13) | 3/3 | 3/3 | 3/3 | 2/3 | tie — **NOT COUNTED** (learning had added teaching signs; filed as "WITH SIGNS") | 10/10 PROVED | probe2 passed try 5 |

Note on model labels: the Gemini-era World 1 run_summary.json files carry a wrong
hard-coded model string ("openai/gpt-oss-120b") — a known labelling bug fixed in the
World 2 books. The model column above follows the kernel/folder record, not that field.

### Era 3 — World 2 exam lives (silent exam, 40-step clock; B/C play each level once in Lives 1–7, 3× in Lives 8–9)
Source: run_summary.json + arms.json + memory_v1.json (audit) in each folder named.

| Life | Date | Crossed | A | B | C | D | E | B vs C | Audit | Probe (round-2) |
|---|---|---|---|---|---|---|---|---|---|---|
| Life 1 (vnext v1) | Nov 28 | YES (10+13) | 3/3 | 2/3 | 3/3 | 1/3 | 2/3 | C won | 10/10 PROVED | passed try 4 |
| Life 2 (v2, STARVED — learning played only L1; Arm A never ran) | Nov 28 | YES (6+4) | — | 1/3 | 2/3 | 2/3 | 2/3 | C won | 6/6 PROVED | passed try 5 |
| Groq side-life | Nov 29–30 | YES (13+15) | 2/3 | — | — | — | — | EXAM NEVER RAN — **SIDE, not counted** | audit never ran (13 unmarked) | FAILED 9 tries |
| Life 3 (v3; Arm A never ran — 429 burst) | Nov 29 | YES (10+16) | — | 2/3 | 1/3 | 1/3 | 2/3 | **B won** | 10/10 PROVED | passed try 4 |
| Life 4 (v4 failed pre-exam; resumed Nov 30) | Nov 29–30 | YES (8+9) | 3/3 | 1/3 | 2/3 | 0/3 | 1/3 | C won | **0 PROVED / 8 GUESSED** | NEVER passed (10 tries) |
| Life 5 (v6) | Dec 1 | YES (8+13) | 3/3 | 2/3 | 2/3 | 1/3 | 2/3 | tie | 8/8 PROVED | passed try 2 |
| Life 6 (v7; Arm A ran but was cut, saved nothing) | Dec 1 | YES (10+13) | — | 2/3 | 0/3 | 2/3 | 2/3 | **B won** | 10/10 PROVED | passed try 6 |
| Life 7 (v8; Arm A cut at 0, saved loudly; learning cut) | Dec 1 | YES (9+9) | cut | 1/3 | 1/3 | 1/3 | 1/3 | tie | 9/9 PROVED | passed try 3 |
| Life 8 (v9) | Dec 2 | YES (8+13) | 2/3 | **0/9** | **0/9** | 1/3 | 0/3 | tie (0–0) | 8/8 PROVED | passed try 7 |
| Life 9 (v10 + resumed exam Dec 3) | Dec 2–3 | YES (7+13) | 2/3 | **1/9** | **3/9** | 1/3 | 0/3 | C won | 7/7 PROVED | passed try 3 |

---

## 2. TOTALS — filed exam lives only (unfiled, not-counted and side runs excluded)

**World 1 (8 filed lives):** B beat C in **2** (Lives 1, 2), tied **3** (v3, Life 7,
Life 9), lost **3** (Life 3, Life 4, Life 8).
Level wins: B **12 of 24**, C **13 of 24**, A 24 of 24, D 8 of 24.

**World 2 (9 filed lives):** B beat C in **2** (Lives 3, 6), tied **3** (Lives 5, 7, 8),
lost **4** (Lives 1, 2, 4, 9).
Level wins: B **12 of 39** plays, C **14 of 39**, D 11 of 27, E 12 of 27
(A played in only 5 of the 9 lives: 11 of 15).

**Overall (17 filed exam lives):** B beat C in **4**, tied **6**, lost **7**.
Level wins: B **24 of 63**, C **27 of 63**.

**Per-level, the sharpest cut in the whole record:**

| World | B on L1 | C on L1 | B on L2 | C on L2 | B on L3 | C on L3 |
|---|---|---|---|---|---|---|
| World 1 | 5 of 8 | 6 of 8 | 5 of 8 | 5 of 8 | 2 of 8 | 2 of 8 |
| World 2 | 6 of 13 | 6 of 13 | 6 of 13 | 4 of 13 | **0 of 13** | **4 of 13** |

In World 2, B is level with C on L1 and **ahead** on L2 — and behind by exactly the
L3 margin (0 vs 4). The whole World 2 deficit is L3. In World 1 the per-level records
are nearly identical and the verdicts are coin-flips decided by single levels.

For reference, the other arms on World 2 L3: A won 3 of the 5 L3 plays it made
(Lives 1, 4, 5), E won 1 of 9 (Life 5), D won 0 of 9. L3 is winnable in the silent
exam — A and even C and E have won it. B never has.

---

## 3. THE PATTERN — YES lives vs NO/tie lives, checked factor by factor

**The four YES lives:**
- **W1 Life 1 (Groq):** B won L1+L2. Its memory even contained a *false* gem note
  ("gems don't affect the exit" — memory_v2.json n7) and B won anyway, because World 1
  feedback teaches during play.
- **W1 Life 2 (Groq):** B won only L2; the verdict came as much from C's collapse
  (C 0/3, its worst life) as from B's strength.
- **W2 Life 3:** margin from L1 alone — both B and C won L2, every arm lost L3
  (Nov 29 log, verified against arms data). Notes named the door pairing exactly.
  E tied B at 2/3.
- **W2 Life 6:** the cleanest YES. C won 0. B's L2 was a perfect 8-step win
  (arms.json: score 97, 8 steps) using the orb lesson; in the same life C held the
  orb on L2 and wandered 40 steps (−35). Legs cut B's way for once. E still tied B.

**Factor checks (each checked against the files, all 17 filed lives):**

- **Audit quality — does NOT separate.** Both World 2 YES lives were all-PROVED
  (10/10), but so were three NO/tie lives (W2L1 10/10 — C won; W2L9 7/7 — C won;
  W2L5 8/8 — tie). The one formally weak audit (W2L4, 0 PROVED / 8 GUESSED) did lose.
  All-PROVED is not sufficient; weak audit is not necessary for a loss.
- **Fire/shield lesson in B's memory — does NOT separate.** The lesson is present in
  the crossed memory of every filed Kaggle life except starved W2L2 (checked in each
  memory_v2.json). B lost L2 in five lives while holding it — in W1L8 B picked up the
  orb (arms.json: 1 pickup) and still wandered all 80 steps (−75) while C won L2 in
  15 steps. And B *won* L2 in W2L2 (73, 32 steps, 1 pickup) with a memory containing
  **no fire lesson at all** — it found the orb by exploring.
- **Door lesson — does NOT separate.** The true pairing's evidence ("The b key opens
  the R door") is present in the crossed memory of **every** filed Kaggle life. The
  rule *wording* is sometimes the false generic "matching type" (W1L1, W1L2, W1L4,
  W1L8, W1L9, W2L1, W2L5) and sometimes the exact pairing (W2L3, W2L6–L9, W1L3, W1L7)
  — "matching" wording appears in two YES lives (W1L1, W1L2) and in NO lives alike.
- **Probe quality — does NOT separate.** YES lives passed the probe on tries 4, 3, 4, 6.
  NO/tie lives passed on tries 1, 2, 3, 4, 5, 7 — and the two World 1 lives whose
  probes FAILED outright (Life 3, Life 4) both lost with B at 0/3, playing on a
  best-effort shell that never proved itself. Probe failure predicts a bad life;
  probe success predicts nothing about B vs C.
- **Arm A (was the day just hard?) — does NOT separate.** A won 3/3 in all 8 filed
  World 1 lives and 3/3 or 2/3 in every World 2 life it completed. The world was
  never too hard in any filed life: the same memory, in V1's body, won nearly
  everything, every time. B's failures are not hard-day failures.
- **Arm E (shuffled memory) — the loudest pattern after L3.** In World 2, E tied B in
  **7 of 9 lives**, beat B once (Life 2), lost once (Life 9). Whatever B's memory is
  doing, a shuffled version of the same memory does it just as well on the scoreboard.
  Standing caveat (Nov 29–Dec 1 logs): E's shuffle keeps the true lesson *texts* in
  the prompt with source/evidence pairings permuted, so E is not a pure placebo — but
  correct pairing, the thing migration is supposed to preserve, bought B nothing
  measurable over shuffled in 8 of 9 lives.
- **Which level produced B's wins:** L1 and L2 only, in both worlds (World 2: 6+6 of
  B's 12 wins; L3: 0). B's wins come exactly where C is equally strong, because those
  levels' lessons are cheap to re-derive in play (see §4, reason 4).
- **In-play marks (does B cite its memory?):** B cites entries in most of its replies
  in the late lives (W2L8: 456 of 456 replies; W2L9: 466 of 477 — memory_visibility.json)
  and still scored 0/9 and 1/9. In W2L5's L3, B named the gem entry in **0 of 40**
  replies (Dec 1 log). Arm D's in-play marks are **0 in every World 2 life that
  records them by arm (Lives 4–9)** — the human shell never cites the memory it
  carries; and in W2L3, D additionally played with an effectively blank memory
  (format mismatch: entries carry one "content" field, the human shell reads other
  fields — Nov 29 record), so D's Life 3 score proves nothing about the human shell.

---

## 4. RANKED REASONS for B's failure over C

**Reason 1 — The one lesson that could separate B from C is missing from every memory
ever written: the gem's use.**
Checked in all 20 filed memory_v2.json files: the gem entries say only "You picked up
a shining gem" / "You can pick up glowing gems" / (from Life 8 on) "use not seen".
No crossed memory in any life states that the gem unseals the exit. W1 Life 1's gem
note states the false opposite ("they don't affect the exit", memory_v2.json n7).
Root cause, from the learning records: the sealed-exit event appears **0 times** in
the World 2 learning records (Life 5 and Life 6 forensics, Dec 1 log) — V1's winning
path always collects the gem *before* testing the exit, so the event "exit refuses
without the gem" is never experienced, and a note cannot state a use that was never
seen. The event exists in exactly one record ever: a Nov 5 stray run that reached the
exit gem-less and was told "The exit is sealed by a gem-shaped lock" — and that run
wrote no memory. Result on the scoreboard: World 2 L3 — B **0 of 13**, C 4 of 13,
and the entire World 2 B-vs-C deficit sits in this one level.

**Reason 2 — Legs dominate: B and C share one shell, and shell quality swings whole
lives while memory watches.**
B and C differ only in the memory block of the same prompt stream; everything else —
parsing, navigation, loop-breaking — is one shared body, and the record shows the body
deciding outcomes: W2L8's shell froze (27 straight steps answering into a wall on L1,
all 40 in another play — Dec 2 log) and B *and* C both scored 0/9; the small-model era
is 0-for-everything because shells crashed at birth or stood as statues (FAILURE_LEDGER);
W2L7's B held the orb with a PROVED orb note and wandered all 40 steps (−35, Dec 1 log);
W1L8's B picked up the orb and wandered 80 steps while C won the same level in 15 steps.
The control that proves the point: A, carrying the same memory in V1's body, won 3/3 in
all 8 filed World 1 lives and 3 of its 5 World 2 L3 plays. The knowledge is sufficient
in a good body. The V2 body is the bottleneck, and it is *shared* — so most of the
score variance is variance C shares, drowning the memory difference.

**Reason 3 — Shuffled memory matches true memory (E ties B in 7 of 9 World 2 lives).**
If the carried content were the active ingredient, B should beat E clearly. It does
not (E: beat B in W2L2, tied 7, lost W2L9; E even won an L3, in Life 5, by stepping on
the gem while exploring). With the standing caveat that E's prompt still contains the
true lesson texts (pairings permuted), the honest reading is: whatever advantage B has
over C does not come from the *correct pairing* of lessons to evidence — the part the
whole migration apparatus exists to preserve.

**Reason 4 — C is strong because the cheap lessons re-derive themselves in play.**
C has the same mind and sees the same map. On L1, bumping a door in World 1 feedback
names the needed key outright; in silent World 2, C still won L1 as often as B
(6 of 13 each). On L2, the shield orb lies on or near the natural path — W2L5
forensics (Dec 1 log): C's L2 win came from picking up the orb that "lies right on
the top path — any exploring player picks it up". Memory can only pay where
re-derivation is expensive: death (L2's fire) and the sealed exit (L3). On L2 B's
edge is real but small (6 vs 4 in World 2). On L3 the paying lesson is missing
(reason 1). There is no third place for memory to earn.

**Reason 5 — Memory is present, and even cited, but does not steer the decisive moves.**
The micro-test (Nov 11, results file): 30 of 30 trials identical across true, empty,
false, reworded and real memory — changing only the memory changed no action at the
tested decision point. In full play, B's citation rate is high in the late lives and
its scores are still 0/9 and 1/9 (W2L8, W2L9); in the one fully traced L3 (W2L5), B
reached the exit, was refused twice, and never acted on the gem entry it carried —
while E won that L3 by exploring onto the gem. Presence in the prompt, and even
citation in the reply, is not the same as the memory changing the route.

**Reason 6 — False and soft notes hurt in specific lives (contributing, not controlling).**
Day one (7B pilot): the door rule was corrupted at *writing* — notes claimed r→R and
b→B from a b→R observation (Nov 5 log). 14B lineage 9: contradictory notes crossed
together (n1 "b opens R" true; n2/n8 "r opens R" false, all carrying the same true
evidence quote — the gates check evidence verbatim, not statement truth; Nov 11 log).
W1L9: note n2 states "Keys open doors of the matching type", marked PROVED, against
its own evidence (memory_v2.json) — and that life's shell truncated the memory to
[:12] of 22 entries (shell_v2.py in the Life 9 folder), so B played with half its
memory. W2L4 (0 PROVED / 8 GUESSED) lost. But: all-PROVED audits did not repair the
verdict (World 2 Lives 5–9, all all-PROVED: 1 YES, 3 ties, 1 NO), so note quality
alone is not the controlling variable.

---

## 5. TREND — is B doing better in the fixed-machinery era?

From the table only, three different answers for three different things:

- **Crossing: fixed.** Early era: notes dropped/emptied/reshaped (0 of 10, 0 of 8
  preserved). From the Complete series on: crossing held in every filed run — all 17
  filed exam lives, all 14B/32B lineages.
- **B's raw play: rose once, then flat.** B won 0 levels in the entire small-model era
  (13 ledger lineages, 11 14B lineages, 7B series). With API minds (Groq 120B, then
  Gemini Flash-Lite) B began winning about half of L1/L2 plays — and has stayed there.
- **The B-vs-C verdict: FLAT.** World 1 (Nov 14–27): 2 won / 3 tied / 3 lost.
  World 2 (Nov 28–Dec 3): 2 won / 3 tied / 4 lost. The most-fixed era — World 2
  Lives 5–9, with all-PROVED falsifier audits, the notes-use rule, Gate-2 carries and
  (Life 9) the freeze gate — reads **1 YES, 3 ties, 1 NO**: no better than the first
  World 2 lives. Every machinery fix landed (crossing, audit honesty, probe survival,
  freeze) and the verdict did not move, because the fixes all repaired the *carrying*
  of memory, and the carrying was never the binding constraint. The binding constraints
  are the missing L3 lesson (reason 1) and the shared legs (reason 2).

---

## 6. ONE FIX — highest value, inside the purity line

**Play out the full learning-attempt budget on every learning level — stop ending a
level's learning at the first win.**

Why this one: reason 1 is the only gap that is purely *missing knowledge*, and its
cause is structural. Learning currently ends a level at the first win, and the winning
path always collects the gem before reaching the exit — so the one event that teaches
the gem's use (arriving at the exit *without* the gem) is excluded by the stopping
rule, not by the mind's ability. It happened the one time an agent reached the exit
gem-less (Nov 5 stray run) — in a run that wrote no memory. Extra attempts after a
win give V1 more paths through levels it already plays: on some attempts it will test
the exit first (in L5's open room the exit is reachable without the gem), the event
enters the learning record, and the mind can write the note itself.

Purity check: no signs added; no goal/legend/history given; no note hand-written —
the mind still writes every note from its own record; the exam is untouched (same
levels, same silence, same 40-step clock); C is not weakened — C still gets the same
shell and an empty memory; B and A simply learn from a fuller record of the *same*
learning phase. It changes the learning protocol, not the test.

Cost: learning episodes run up to 120 step-calls. Worst case, +2 attempts × 4 levels
adds roughly 500–900 calls per life; realistically less, since attempts end early on
wins and deaths (recent full lives ran ~1,300–2,200 calls, so plan on about a third
more per life — still one life per Pacific day). It needs several lives to judge: it
raises the *chance* the gem lesson exists in memory; it does not guarantee V1 tests
the exit first on any given attempt, and even with the lesson written, reasons 2, 3
and 5 (legs, the E-tie, steering) remain standing. This fix removes the one gap that
is purely missing knowledge. It does not promise a YES.

---

## Sources and disagreements

- All Kaggle-era numbers: run_summary.json / arms.json / memory_v1.json /
  memory_v2.json / memory_visibility.json in the folders named in the tables, under
  ~/workspace/research/memory-migration/kaggle_runs/ (duplicate copies under
  lineage_extracted/ are identical and were counted once) and
  groq_life/agi_brick_pool_data/ for World 1 Life 1.
- Era 0: FAILURE_LEDGER.md. Era 1: per-folder run_summary.json + SCOREBOARD_14B.md
  (the two agree wherever both speak).
- **Disagreement found and resolved:** the Nov 26 daily log says of World 1 Life 8
  that "B's notes say nothing about fire, shield or gem". The life's own files say
  otherwise: memory_v1.json notes n6/n7 state the shield-orb lesson plainly, and
  memory_v2.json carries it across. This report trusts the memory files — they are
  the artifacts B actually played with. What Life 8's memory genuinely lacked was a
  *fire-death* note (learning never died: V1 took the orb at step 3 and walked
  through, Nov 26 log) and any gem use. B lost L2 holding the shield lesson and the
  orb itself — which strengthens reason 2, not the log's reading.
- **Disagreement noted:** an earlier summary of this project credits World 1 Life 8's
  memory with "NO fire/shield/gem lesson" and the filed totals "B 15, C 14 of 27" —
  those totals include the UNFILED Flash-Lite v2 life (reported B 3/3, C 1/3). This
  report's totals exclude it, as ordered; with it, World 1 would read B won 3, tied 3,
  lost 3, and nothing in §§3–5 changes.
- World 2 Life 3's Arm D caveat (format mismatch → effectively blank memory) is from
  the run record; D's other lives are unaffected by that specific fault, though D's
  in-play citation count is 0 in every by-arm record (Lives 4–9).
