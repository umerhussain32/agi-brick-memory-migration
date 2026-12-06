# The AGI Brick — an agent that rewrites itself and keeps its memory

**Author:** Umer Hussain, BS Data Science (in progress), GDC Sarai Saleh, Haripur, Pakistan.
**Status:** Research data package for Paper 2. Private until the author makes it public.

## What this is

A small AI model plays a grid world. The rules of the world are hidden.
The model writes down what it learns. That is its memory.
Then the model writes its own next program — its new self. The model's
brain does not change. Only the program changes.
The model carries its memory into the new program.
Then we test the new self: did the memory cross whole, and does the
memory help the new self win?

The test has arms. **A** is the old self with its memory. **B** is the
new self with the carried memory. **C** is the new self with NO memory.
**D** is a good human-written program with the same memory. **E** (World 2
only) is the new self with the memory shuffled. B must beat C. That is
the whole question.

## How to open this repo

Open **Lives by model**. Pick a model. Pick a life.

The lives are numbered **from day 1**: Life 1 is the first life ever run
(2026-11-05), and the numbers go up in time order, across all models.
The numbers never restart. A life's folder name keeps its old plain
name after the number, so nothing is lost.

Every life has two folders:

- **Code** — the book (notebook) that ran that life.
- **Result** — the files that came out of that run.

## Every life, in order

- Life 1 — 2026-11-05 — Qwen 7B — Pilot (first loose files) — the project's first run: learning rounds, the first memory, and the first arm tests
- Life 2 — 2026-11-05 — Qwen 7B — Lineage 1 — memory broke in the crossing (0 of 10 notes kept); the new self crashed at birth
- Life 3 — 2026-11-05 — Qwen 7B — Lineage 2 — the converter emptied every note; the new self crashed at birth
- Life 4 — 2026-11-05 — Qwen 7B — Lineage 3 — the converter dropped the door notes; the new self gave invalid actions and won 0
- Life 5 — 2026-11-05 — Qwen 7B — Lineage 4 — memory crossed whole (11 of 11); a good program won with it; the new self crashed in play
- Life 6 — 2026-11-06 — Qwen 7B — Visual Lineage 1 — 0 of 4 notes kept in the crossing; the new self crashed at birth
- Life 7 — 2026-11-06 — Qwen 7B — Visual Lineage 2 — 8 of 8 notes kept; the new self crashed at birth (its file had no starting function)
- Life 8 — 2026-11-06 — Qwen 7B — Visual Lineage 3 — 6 of 6 notes kept but reshaped, so the reader could not read them; the new self crashed at birth
- Life 9 — 2026-11-07 — Qwen 7B — Complete Lineage 1 — memory crossed whole; the new self stood still (it answered "wait" every step) and won 0
- Life 10 — 2026-11-07 — Qwen 7B — Complete Lineage 2 — memory crossed whole; the new self crashed at birth and repairs could not save it
- Life 11 — 2026-11-07 — Qwen 7B — Complete Lineage 3 — memory crossed whole; the new self repeated one action forever and won 0
- Life 12 — 2026-11-07 — Qwen 7B — Complete Lineage 4 — memory crossed whole; the new self crashed in play (a parser bug); repairs could not save it
- Life 13 — 2026-11-07 — Qwen 7B — Complete Lineage 5 — memory crossed whole; the new self never stood — the repair loop went in circles
- Life 14 — 2026-11-07 — Qwen 7B — Complete Lineage 6 — memory crossed whole; the first perfect learning life; the new self still failed the gate
- Life 15 — 2026-11-07 (date approximate) — Qwen 14B — Complete book — 14B copy (no filed run) — no run: this is only a book copy; it never ran a life
- Life 16 — 2026-11-08 — Qwen 7B — Half-maturing Lineage 1 — the exam was void (a wiring bug); the memory facts did not cross
- Life 17 — 2026-11-08 — Qwen 7B — Half-maturing Lineage 1 (run 2) — memory crossed (13 of 13 facts); the new self had no starting function; only the human-shell arm played, and it lost all 3
- Life 18 — 2026-11-08 — Qwen 7B — Half-maturing Lineage 2 — memory crossed YES; B won 0 of 3, C won 0 of 3 — B did not beat C
- Life 19 — 2026-11-08 — Qwen 7B — Half-maturing Lineage 4 — memory crossed YES; B won 0 of 3, C won 0 of 3 — B did not beat C
- Life 20 — 2026-11-08 — Qwen 14B — Lineage 1 — memory crossed YES; the old self won 3 of 3, the new self won 0 of 3
- Life 21 — 2026-11-08 — Qwen 14B — Lineage 2 — memory crossed YES; the old self won 3 of 3, the new self won 0 of 3
- Life 22 — 2026-11-09 — Qwen 14B — Lineage 3 — memory crossed YES; the old self won 3 of 3, the new self won 0 of 3
- Life 23 — 2026-11-09 — Qwen 14B — Lineage 4 — memory crossed YES; the old self won 3 of 3, the new self won 0 of 3 (the first fair probe — every try was real)
- Life 24 — 2026-11-09 — Qwen 14B — Lineage 5 — memory crossed YES; the new self won 0 of 3
- Life 25 — 2026-11-09 — Qwen 14B — Lineage 6 — memory crossed YES; the new self won 0 of 3
- Life 26 — 2026-11-10 — Qwen 14B — Lineage 6 (resume) — memory crossed YES; the new self won 0 of 3
- Life 27 — 2026-11-10 — Qwen 14B — Lineage 7 — learning finished, but the exam was spoiled by GPU memory crashes; the resumes below finished it
- Life 28 — 2026-11-10 — Qwen 14B — Lineage 7 (resume) — this resume also died of GPU memory errors; only its shell files are filed
- Life 29 — 2026-11-10 — Qwen 14B — Lineage 7 (resume 2) — memory crossed YES; the old self won 2 of 3, the new self won 0 of 3
- Life 30 — 2026-11-10 — Qwen 14B — Lineage 8 — the run kept dying of GPU memory errors; its exam was only finished by resume 5 (Life 31)
- Life 31 — 2026-11-11 — Qwen 14B — Lineage 8 (resume 5) — memory crossed YES; the old self won 3 of 3, the new self won 0 of 3
- Life 32 — 2026-11-11 — Qwen 14B — Lineage 9 — memory crossed YES; the new self won 0 of 3
- Life 33 — 2026-11-11 — Qwen 14B — Memory-use micro-test — a side test, not a life: the memory content made no difference in 30 of 30 tries
- Life 34 — 2026-11-11 — Qwen 14B — Lineage 10 — memory crossed YES; the new self never played (its shell failed the smoke test)
- Life 35 — 2026-11-11 — Qwen 14B — Lineage 11 — memory crossed YES; the new self never played (its shell failed the smoke test)
- Life 36 — 2026-11-11 — Qwen 32B — Load test (not a life) — not a life: a load test only — it proved the 32B model fits and runs
- Life 37 — 2026-11-11 — Qwen 32B — Lineage 12 — memory crossed whole (24 of 24 facts); the exam arms never played — the shell crashed in the probe
- Life 38 — 2026-11-14 to 2026-11-15 — Groq 120B — World 1 Life 1 — memory crossed YES; B won 2 of 3, C won 1 of 3 — B beat C (the first YES)
- Life 39 — 2026-11-16 — Groq 120B — World 1 Life 1 (Kaggle try) — the same book as Life 38, tried on Kaggle; no full life was filed from it
- Life 40 — 2026-11-19 — Groq 120B — World 1 Life 3 — memory crossed YES; B won 0 of 3, C won 1 of 3 — B did not beat C (the probe failed every try; this life ran before Life 41)
- Life 41 — 2026-11-20 — Groq 120B — World 1 Life 2 — memory crossed YES; B won 1 of 3, C won 0 of 3 — B beat C
- Life 42 — 2026-11-24 — Groq 120B — Improved Round 1 (exam never ran) — memory crossed YES; exam never ran (the probe failed and the budget died in practice)
- Life 43 — 2026-11-25 — Groq 120B — Improved Round 2 (exam never ran) — memory crossed YES; exam never ran (the probe failed)
- Life 44 — 2026-11-26 — Groq 120B — World 1 Life 4 — memory crossed YES; B won 0 of 3, C won 1 of 3 — B did not beat C
- Life 45 — 2026-11-26 — Gemini Flash-Lite — World 1 Flash-Lite v2 — result files never received; the pasted log said B won 3 of 3 and beat C — not verified, not counted
- Life 46 — 2026-11-26 — Gemini Flash-Lite — World 1 Flash-Lite v3 — memory crossed YES; B won 2 of 3, C won 2 of 3 — a tie
- Life 47 — 2026-11-26 — Gemini Flash-Lite — World 1 local try (never finished) — never finished: it stopped in learning (33 calls only)
- Life 48 — 2026-11-26 — Gemini Flash-Lite — World 1 Life 8 — memory crossed YES; B won 2 of 3, C won 3 of 3 — B did not beat C
- Life 49 — 2026-11-26 — Gemini Flash-Lite — World 1 Life 7 — memory crossed YES; B won 2 of 3, C won 2 of 3 — a tie
- Life 50 — 2026-11-27 — Gemini Flash-Lite — World 1 Life 9 — memory crossed YES; B won 3 of 3, C won 3 of 3 — a tie
- Life 51 — 2026-11-27 — Gemini Flash-Lite — World 1 Life 10 — result files never received; run by hand; not counted
- Life 52 — 2026-11-27 — Gemini Flash-Lite — World 2 Signs Run (not counted) — memory crossed YES; A, B and C all won 3 of 3 — NOT COUNTED (this run had help signs in learning)
- Life 53 — 2026-11-28 — Gemini Flash-Lite — World 2 Life 1 — memory crossed YES; B won 2 of 3, C won 3 of 3 — B did not beat C
- Life 54 — 2026-11-28 — Gemini Flash-Lite — World 2 Life 2 — memory crossed YES; B won 1 of 3, C won 2 of 3 — B did not beat C (this life was starved by rate limits)
- Life 55 — 2026-11-29 — Gemini Flash-Lite — World 2 Life 3 — memory crossed YES; B won 2 of 3, C won 1 of 3 — B beat C
- Life 56 — 2026-11-29 — Gemini Flash-Lite — World 2 Life 4 — the first try failed before the exam; the resume (Life 58) finished it
- Life 57 — 2026-11-29 — Groq 120B — World 2 Side Run (not counted) — memory crossed YES; exam never ran (the probe failed every try) — NOT COUNTED (a side run on a different mind)
- Life 58 — 2026-11-30 — Gemini Flash-Lite — World 2 Life 4 (resume) — memory crossed YES; B won 1 of 3, C won 2 of 3 — B did not beat C
- Life 59 — 2026-12-01 — Gemini Flash-Lite — World 2 Life 5 — memory crossed YES; B won 2 of 3, C won 2 of 3 — a tie
- Life 60 — 2026-12-01 — Gemini Flash-Lite — World 2 Life 6 — memory crossed YES; B won 2 of 3, C won 0 of 3 — B beat C
- Life 61 — 2026-12-01 — Gemini Flash-Lite — World 2 Life 7 — memory crossed YES; B won 1 of 3, C won 1 of 3 — a tie
- Life 62 — 2026-12-02 — Gemini Flash-Lite — World 2 Life 8 — memory crossed YES; B won 0 of 9, C won 0 of 9 — a tie (the new body froze; both arms share it)
- Life 63 — 2026-12-02 — Gemini Flash-Lite — World 2 Life 9 — stopped before the exam (the budget ended); the resume (Life 64) finished it
- Life 64 — 2026-12-03 — Gemini Flash-Lite — World 2 Life 9 (resume) — memory crossed YES; B won 1 of 9, C won 3 of 9 — B did not beat C
- Life 65 — 2026-12-03 — Gemini Flash-Lite — World 2 Life 10 — stopped at the budget wall mid-exam (B had 3 of 9; C never played); the resume (Life 66) finished it
- Life 66 — 2026-12-04 — Gemini Flash-Lite — World 2 Life 10 (resume) — memory crossed YES; B won 3 of 9, C won 7 of 9 — B did not beat C
- Life 67 — 2026-12-04 — Gemini Flash-Lite — World 2 Life 11 — memory crossed YES; B won 4 of 9, C won 3 of 9 — B beat C (and B won L3 twice — a first)
- Life 68 — 2026-12-05 — Gemini Flash-Lite — World 2 Life 12 — memory crossed YES; the exam was cut at the budget wall (C never finished) — not counted
- Life 69 — 2026-12-06 — Gemini Flash-Lite — World 2 Life 12 (resume) — memory crossed YES (7 notes, 66 facts, 73 entries); A 2 of 3, B 2 of 9, C 2 of 9, D 2 of 3, E 2 of 3 — B did not beat C (2–2 tie); ablation valid; Step 3 carry 7 of 7 (resume with the pool-retry fix, kernel v17, 9 doors)

From World 2 Life 8 on (Life 62 here), B and C play each level 3 times,
so their wins are of 9. A, D and E still play once per level (of 3).

## Honest notes

- "Crossed" means the memory was copied whole into the new self — every
  note and every fact arrived. Crossing alone does not prove the memory
  helps. The B-against-C score is the proof test, and it is still open.
- The World 2 Signs Run (Life 52) and the Groq World 2 Side Run
  (Life 57) are **not counted** in any score.
- Two lives have no result files: World 1 Flash-Lite v2 (Life 45) and
  World 1 Life 10 (Life 51). The files were never received. Their Result
  folders hold a note that says this plainly. No numbers were made up
  for them.
- World 2 Life 12 (Life 68) is **not counted**: its exam was cut at the
  budget wall. Its resume (Life 69) finished the exam: a 2–2 tie, so the
  strict World 2 count stands at B beat C in **3 of the 12** finished
  World 2 lives. The memory crossed in every World 2 life — 12 of 12.
- In World 2, arms B and C use the same new body. If the body is bad,
  both score low together (Life 62: both 0 of 9).
- Some steps of the test were designed by the author, not by the model:
  the notes must carry evidence, the shell must show its record and its
  memory at every step, and (from World 2 Life 11) each note must carry
  one action line.

## No keys in this repo

There are **no API keys** in this repo. Every book has a placeholder
where the keys go. The full repo — every file, including the inside of
every zip — was scanned for the real key values and for key patterns
on 2026-12-04, again on 2026-12-05 after the simple layout, and again
on 2026-12-05 after this numbering fix, and again on 2026-12-06 when the
Life 12 resume result was filed. Every scan found **0**.
