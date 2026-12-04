# World 2 VNext — one-page design (2026-11-28)

**Approved by Umer, 2026-11-28** ("do it and run it on available quota time
after 1 pm"), from his own filters that morning: only solutions *not yet
implemented*, *inside the brick*, that can make **B beat C** — plus the exam
clock. The strict World 2 series has not run a life yet, so every condition
below is declared **before Life 1**. Nothing is restarted; the count simply
starts under the full conditions.

## The principle

C fails only when **discovering is expensive and knowing is cheap**. All
conditions are exam-hall conditions: identical for every arm, nothing fed to
anyone, nothing taken from C.

## Conditions (declared before Life 1)

1. **Silent exam** (as built 2026-11-27): the world acts, does not teach.
2. **Exam clock: 40 steps** (was 80). Measured basis: the oracle's direct
   routes are L1 12, L2 8, L3 11 steps. 40 ≈ 3× the longest route — room
   for a wrong turn and recovery, not for full exploration. Same clock for
   Arm A, the probe, arms B/C/D/E, the ladder and check plays. Learning
   keeps 120 steps.
3. **Lever 1 — truer memory (contract form).** The audit's *questions* get
   harder: each rule restated as IF–THEN; a supporting line; any line that
   speaks AGAINST it; what would prove it wrong; PROVED only with support
   and no standing contradiction. Our code checks **form only** — every
   named line is an exact copy from the life record, every note answered.
   It never judges the verdict. **Migration Gate 2:** the migration contract
   must carry each note's audit mark into its entry; the checker verifies
   mark preservation and no duplicate source_ids. Form only.
4. **Lever 2 — memory seen (contract form).** SHELL_SPEC gains Rule 6:
   show **every** crossed entry, whole, in the step prompt; never cut the
   list. Which entries matter is the mind's judgment in its thinking — not
   a reason to hide the rest. Step prompts are recorded; the score measures
   and reports how many entries' main text reached the prompts
   (`memory_visibility.json`). A cut, if the mind still makes one, becomes
   visible in the record.
5. **Arm E — shuffled memory.** Same shell, same entries, same lengths —
   each entry's main text rotated onto the next entry (wrong pairings).
   A control of this same experiment: if B beats E as well as C, it is the
   *content* that helps, not the prompt's size.
6. **Reporting fixes.** `run_summary.json` builds its learning list from
   the logs (L5 no longer omitted); the model label is set truthfully
   (`gemini-3.5-flash-lite`).

## NOT in this build (deliberate)

- The cross-mechanic probe widening (one change-family at a time) and
  harness-side practice selection (it would take the redesign decision
  away from the mind).
- New levels, changed pairings, the transfer question, generations
  V2→V3→… — new experiments, for later decisions.

## Success rule (unchanged, fixed in advance)

B beats C **on wins**, on this unchanged test, again and again. Scores and
steps are recorded as always and reported second. One life proves nothing;
every life is reported.

## Status (2026-11-28, ~09:50 PKT)

Built and oracle-proven the same morning: `AGI_Brick_Life_GEMINI_WORLD2_VNEXT_on_Kaggle.ipynb`
(46 cells; builder `build_gemini_vnext_notebook.py`; patches in `vnext_patches.py`;
rig `test_gemini_vnext_notebook.py` — full life executes, regime verified, plus a
unit test proving the new audit stores support/contradiction/falsifier, drops a
fake proof line, and Gate 2 catches a lost mark and a duplicate source_id).
Two build bugs were caught and fixed by the rig: a triple-escaped newline in
the prompt recorder, and the model label (the board cell imports the module
before Setup, so Setup now sets `ab.MODEL` directly). Launch: today 13:05 PKT
(fresh quota), replacing the earlier strict-book launch — the strict series
never ran, so World 2 Life 1 runs under these full conditions.

## Life 2 fixes (approved by Umer 2026-11-28, "fix all")

Life 1's diagnosis (from its files): the notes were soft — one repeated the
false "matching doors" rule and the audit's contradiction hunt returned
empty ten times; the entries were all *seen* (23/23) but nothing made the
mind *use* them in play; and B was slow on every level (shell quality).
Three machinery fixes, the exam unchanged (silence, clock 40, same levels
and arms — the World 2 count continues at Life 2):

1. **The falsifier is tried.** The audit now requires, per rule: the
   falsifier named, then a search of the record for that event — the exact
   line if it happened, or its absence. PROVED requires support, no
   contradiction, and the falsifier absent. A claim too soft to have a
   falsifier stays GUESSED.
2. **Rule 7 — memory used in play.** Each step's thinking must name the
   entry it acts on (or "no entry applies") and note which entry a
   surprise proved wrong. Step replies are recorded; the score reports
   the in-play marks.
3. **The cross-mechanic probe.** A shell that wins the entry probe must
   also survive Q1–Q4 (door, fire, portal, gem) without crashing before
   it becomes the exam body. Wins there are not required — the ladder
   still does the improving.

Built and oracle-proven the same day (`..._VNEXT2_on_Kaggle.ipynb`; rig
includes a unit test: a PROVED mark whose falsifier happened is dropped).
Life 2 launches 2026-11-28 on the day's remaining quota (~2,688 of 4,320
calls left after Life 1) as version 2 of the VNext kernel.

## Life 2 outcome (2026-11-28 ~16:45 PKT) — starved, not a fair test

Life 2 completed with B 1/3, C 2/3 (B>C NO) — but learning played ONLY L1:
the run hit a 429 wall 46 seconds in (Life 1 + Life 2 shared one Pacific day
on the same keys; the real per-project daily caps were nearly spent by Life
1's 1,632 calls). Three phases stopped cleanly on it (learning, Arm A, the
ladder). The Q gate PASSED (Q1/Q2 won, Q3/Q4 lost, no crashes). The in-play
marks were recovered by hand: 767 of 1,161 step replies named an entry —
Rule 7 worked in play. RULE, learned the hard way: ONE life per Pacific
day per key set (reset 1:00 PM PKT); the pool's self-count is per session,
Google counts per project per day. Also fixed: the recorder now stores
str(reply) — step replies arrive as lists, which crashed the score cell's
measure in Life 2 (the oracle rig never saw it, it returns strings).

## Life 4 fixes (built 2026-11-29, on Umer's "Ok do it"; machinery only — the exam is unchanged, so the World 2 count continues)

1. **The rate-limit trap is fixed.** A 429 whose wording mentions the daily limit no longer closes a door for the whole day (Google sends that wording for short bursts too; it cost Life 2 its learning + Arm A, and Life 3 its Arm A). The door now rests 90 seconds; PoolMind.ask waits out rests (bounded at 15 minutes per ask, tried-set cleared after a wait); a truly spent day still stops the run via the recorded-call cap. Proven by test_gemini_rest.py (ask survives 3 daily-wording 429s, no door closed; permanent 429s still stop cleanly) and the full test_gemini_pool.py suite (its Test B updated to the new contract).
2. **Arm E is fully wrong.** Lives 1–3 rotated only each entry's longest field, so evidence quotes and marks stayed in place — E's memory was half-true. Now each entry keeps its source_id but receives the NEXT entry's whole content (every other field). Proven by a rig unit test (ids stay, statement+quote+mark all move, original not mutated).
3. **In-play marks per arm.** phase_arms and phase_check_plays tag step records step2-B/C/D/E; the recorder accepts any step* tag; the score cell reports marks per arm plus the total, saved as in_play_marks_by_arm. Proven two ways: the oracle rig (full life + unit asserts) and the delivered score cell executed against Life 3's real files — it reproduced the known totals exactly (26/26 visibility, 527 of 993 marks) with an empty per-arm table (Life 3's records predate the tags).
- NOT built: fix 4 (aim the audit's falsifier at the claim's weak spot) — offered as optional; Umer's "do it" covered 1–3. It goes in only on his word.
- Life 4 launch: scheduled for Mon 2026-11-30 after the 1:00 PM PKT reset (one life per Pacific day per key set), kernel agi-brick-gemini-world2-vnext-life, next version.

## Update (2026-11-29 evening): fix 4 built; Life 4 launched the same day

- **Fix 4 BUILT** (Umer: "Add that fix too"): the audit's falsifier must be the ONE event that would hurt the claim MOST — a specific rival event naming the claim's own things (e.g. a different key opening that same door), not a bare negation; and a PROVED mark must now show **closest_line**, the record line nearest to the falsifying event (form-checked as an exact copy; PROVED without it is dropped). Counts gain `closest_shown`. Proven in the rig: a fabricated PROVED reply without closest_line is dropped; with it, the line is stored and counted; the full oracle life still passes.
- **L3 — checked, no machinery fix exists that does not touch the exam.** L3's map: the only way to the gem/exit half is the portal pair. The level is alive (C won it in Lives 1 and 2: 73 and 91) and Life 3's gate-passing shell had already won the portal practice level Q3 (92) — so practice/gates were not the binding constraint; the failure is exploration variance in silence. Life 3's log cannot show WHY (arm plays keep no step logs and the prompt log is untagged — the gap fix 3 closes from Life 4 on). Changing the silence map, the clock, or the levels would change the declared exam and restart the count.
- **Life 4 launched NOW (2026-11-29 ~20:20 PKT, kernel v4, RUNNING verified)** — not tomorrow. Umer's challenge was right: the one-life-per-day rule came from Life 2's starvation, which the later code proof showed was the 429 WORDING TRAP (doors closed at ~5 recorded calls/door), not the true daily cap — and fix 1 removes the trap. Evidence the day has room: on 2026-11-27 the same 9 keys completed 3,508 calls in one Pacific day (Life 9: 1,884 + signs run: 1,624, both finished — so 3,508 is a floor for the ceiling, not the ceiling). Today's spend before Life 4: Life 3's 1,632 calls. Tomorrow's launcher cron was removed; the 30-min watcher (kaggle-world2-vnext4-watch) will file and report Life 4.

## Update 2026-12-01 — the 3 probe fixes + Life 5

Umer picked "fix the probe first, then Life 5". The fixes (from probe-fix-spec-2026-11-30.md, written from the resumed Life 4 files) are three SHELL_SPEC lines in agi_brick_groq.py: (1) _parse_grid's return shape stated (tuple — unpack, never .get); (2) the banned words gridworld/RULESET/NAIVE_RULES named in the spec; (3) Rule 6 — visited set, no straight step back, change direction after 3 visits to one cell. Book rebuilt, rig FULL PASS. Life 5 launches 2026-12-01 13:05 PKT (after the reset; the resumed Life 4 spent 1,808 calls in the prior Pacific day). Exam unchanged — Life 5 is the 5th counted life (count: YES 1 of 4).
