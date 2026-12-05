# The AGI Brick — an agent that rewrites itself and keeps its memory

**Author:** Umer Hussain, BS Data Science (in progress), GDC Sarai Saleh, Haripur, Pakistan.
**Status:** Research data package for Paper 2 (the full-lives journal paper). Private until the author makes it public.

## What this is

A small AI model plays a grid world. The rules of the world are hidden.
The model writes down what it learns. That is its memory.
Then the model writes its own next program — its new self. The model's
brain does not change. Only the program changes.
The model carries its memory into the new program.
Then we test the new self. Did the memory cross whole? And does the
memory help the new self win?

## How to open this repo

Open **Lives by model**. Pick a model. Pick a life.

Every life has two folders:

- **Code** — the book (notebook) that ran that life.
- **Result** — the files that came out of that run.

The other folders:

- **Shared code** — the engine and tools that all lives used.
- **Designs and specs** — the plans, the fix notes, and the failure ledger.
- **Papers** — the paper files. `Papers/RESULTS.md` has the full table,
  with every number read from the run files.
- **Old packages** — the old zip packages.

## The test

- **Arm A** — the old self, with its memory.
- **Arm B** — the new self, with the carried memory.
- **Arm C** — the new self, with NO memory.
- **Arm D** — a good human-written program, with the same memory.
- **Arm E** — the new self, with the memory shuffled (World 2 only).

B must beat C. That is the whole question.

## Scores — the first lineages (Qwen, local models)

- **Qwen 7B lineages** (the first tries): the memory often broke on the
  way, and the new self crashed or stood still. It won 0 levels.
- **Qwen 14B lineages 1–11** and **Qwen 32B lineage 12**: the memory
  crossed whole every time. But the new self won 0 of the 27 exam levels
  it played. A good program with the same memory won the levels.
  The memory was good. The body the model wrote for itself was weak.

## Scores — World 1 (the model can see the feedback)

| Life | Model | Memory crossed | B wins | C wins | B beat C? |
|---|---|---|---|---|---|
| Life 1 | Groq 120B | YES | 2 of 3 | 1 of 3 | **YES** |
| Life 2 | Groq 120B | YES | 1 of 3 | 0 of 3 | **YES** |
| Life 3 | Groq 120B | YES | 0 of 3 | 1 of 3 | NO |
| Improved Round 1 | Groq 120B | YES | exam never ran | — | — |
| Improved Round 2 | Groq 120B | YES | exam never ran | — | — |
| Life 4 | Groq 120B | YES | 0 of 3 | 1 of 3 | NO |
| Flash-Lite v2 | Gemini Flash-Lite | result files never received | — | — | not counted |
| Flash-Lite v3 | Gemini Flash-Lite | YES | 2 of 3 | 2 of 3 | NO (tie) |
| Life 7 | Gemini Flash-Lite | YES | 2 of 3 | 2 of 3 | NO (tie) |
| Life 8 | Gemini Flash-Lite | YES | 2 of 3 | 3 of 3 | NO |
| Life 9 | Gemini Flash-Lite | YES | 3 of 3 | 3 of 3 | NO (tie) |
| Life 10 | Gemini Flash-Lite | result files never received | — | — | not counted |

In the 8 World 1 lives with files, B beat C in **2**.

## Scores — World 2 (the exam is silent; Gemini Flash-Lite)

From Life 8 on, B and C play each level 3 times, so wins are of 9.

| Life | Memory crossed | B wins | C wins | B beat C? |
|---|---|---|---|---|
| Life 1 | YES | 2 of 3 | 3 of 3 | NO |
| Life 2 | YES | 1 of 3 | 2 of 3 | NO |
| Life 3 | YES | 2 of 3 | 1 of 3 | **YES** |
| Life 4 | YES | 1 of 3 | 2 of 3 | NO (first try failed; a resume finished it) |
| Life 5 | YES | 2 of 3 | 2 of 3 | NO (tie) |
| Life 6 | YES | 2 of 3 | 0 of 3 | **YES** |
| Life 7 | YES | 1 of 3 | 1 of 3 | NO (tie) |
| Life 8 | YES | 0 of 9 | 0 of 9 | NO (tie — the new body froze; both arms share it) |
| Life 9 | YES | 1 of 9 | 3 of 9 | NO |
| Life 10 | YES | 3 of 9 | 7 of 9 | NO |
| Life 11 | YES | 4 of 9 | 3 of 9 | **YES** |
| Life 12 | YES | 2 of 9 | did not finish (the day budget ended) | not counted |

Strict count: B beat C in **3 of the 11** finished World 2 lives.
The memory crossed in every World 2 life — **12 of 12**.

## Honest notes

- "Crossed" means the memory was copied whole into the new self — every
  note and every fact arrived. Crossing alone does not prove the memory
  helps. The B-against-C score is the proof test, and it is still open.
- The World 2 Signs Run and the Groq World 2 Side Run are **not counted**
  in any score. Their folders say so.
- Two lives have no result files: World 1 Flash-Lite v2 and World 1
  Life 10. The files were never received. Their Result folders hold a
  note that says this plainly. No numbers were made up for them.
- In World 2, arms B and C use the same new body. If the body is bad,
  both score low together (Life 8: both 0 of 9).
- Some steps of the test were designed by the author, not by the model:
  the notes must carry evidence, the shell must show its record and its
  memory at every step, and (from Life 11) each note must carry one
  action line. The paper files say this plainly too.

## No keys in this repo

There are **no API keys** in this repo. Every book has a placeholder
where the keys go. The full repo — every file, and the inside of every
zip — was scanned for the real key values and for key patterns on
2026-12-04, and again after this new layout on 2026-12-05.
Both scans found **0**. See `MANIFEST.md` for what is not in the repo
and why.
