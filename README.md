# The AGI Brick — Self-Rewriting Agent Memory Migration

**Author:** Umer Hussain, BS Data Science (in progress), GDC Sarai Saleh, Haripur, Pakistan.
**Status:** Research data package for Paper 2 (the full-lives journal paper). Private until the author makes it public.

This repository holds the complete record of an experiment series that began on
2026-11-03: can a frozen-weight language model live in a hidden-rule world, write
down what it learned, **rewrite its own agent code**, **convert its own memory
into its successor's new format**, and then — in the new body — do better *because*
the memory crossed?

## The brick (the protocol)

Every life runs the same six beats:

1. **Live** — the model (V1) plays a hidden-rule grid world and learns its rules
   by playing (keys/doors with a crossed pairing, deadly ember tiles, a shield
   orb, portals, a gem that unseals the exit). The rules are never told.
2. **Remember** — the model writes memory notes, each with a verbatim evidence
   quote from its own play record, plus a store of facts.
3. **Audit** — the model's notes are checked (in later lives, by a falsifier
   audit the model itself runs against its record): PROVED or GUESSED.
4. **Rewrite** — the same frozen model writes its own successor agent (the V2
   "shell") from a written specification, sight unseen of V1's code.
5. **Carry** — the model writes the converter and migrates its memory into the
   successor's new format. Gates check the *form* of the crossing (every entry
   present, evidence quotes word-for-word, audit marks carried) — never the
   meaning.
6. **Exam** — the successor is tested, with the world gone silent (World 2) or
   under the original feedback (World 1), in five arms:

| Arm | Body | Memory | Question it answers |
|---|---|---|---|
| A | V1 (original) | its own memory | the ceiling: the mind in its first body |
| B | model-written V2 | **migrated memory** | the brick itself |
| C | model-written V2 | **empty** | the control B must beat |
| D | human-written V2 | migrated memory | is it the memory, or the body? |
| E | model-written V2 | shuffled memory | does the *content* matter, or just having notes? |

Success was fixed in advance (H1): **B beats C**. Crossing (H2) is whether the
memory survives the rewrite at all.

## The two worlds

- **World 1** (Nov 2026): the exam kept the world's feedback. A strong mind
  could re-derive cheap lessons inside the exam itself, so B vs C was close.
- **World 2** (from 2026-11-27): the exam is *closed-book* — identical silent
  feedback for every arm ("Something opens." / "It will not open." / "The play
  ends."), exam clock 40 steps. Only what crossed in memory can help.

Scoring: −1 per step, +5 per pickup, +100 for a win, −50 for a death. From
World 2 Life 8, arms B and C each play every exam level 3 times (wins of 9);
A, D, E play once per level (wins of 3).

## How the folders map to the story

- `notebooks/` — every notebook that ran or builds a life.
  - `world1/` — the World 1 books (PHASES, plain Gemini, IMPROVED, the ran Life 1 book).
  - `world2/` — the World 2 books (VNEXT, VNEXT2 with all fix rounds, CLOSED_BOOK).
  - `resumes/` — the resume books for Lives 4, 9 and 10 (a resume restores a
    half-finished life's saved state and plays only what is missing).
  - `lineages/` — the pre-exam era books (Colab/half-maturing lineages, local models).
  - `side-runs/` — the Groq World 2 side-life book, the 32B load test, the memory-use test.
- `code/` — the Python modules the books are built from (`groq_life/` holds the
  core engine: `agi_brick_groq.py`, `improve.py`, `improve2.py`, the stub rig),
  the builders (`build_*.py`), the patches (`vnext_patches.py` and friends) and
  the rigs (`test_*.py`). `code/build-scratch/` holds the rigs' test fixtures.
- `results/` — the evidence. `results/kaggle_runs/<folder>/` is one filed run,
  exactly as downloaded (data under its `gemini_life_data/` or
  `agi_brick_pool_data/` subfolder). `results/lineages/` holds the pre-exam
  lineage folders, `results/local-runs/` the local runs (including World 1
  Life 1's pool data), `results/root-artefacts/` the earliest pilot artefacts,
  and `results/legacy-public-repo/` an early partial public snapshot.
- `docs/` — the design documents, fix specifications, the failure ledger, the
  paper skeleton and plans. Start with `docs/FAILURE_LEDGER.md` for the first
  era and `docs/B-FAILURE-DIAGNOSIS-2026-12-03.md` for the whole-story diagnosis.
- `archives/` — the zip packages shared along the way (2026-11-27 share set and
  the early life zips). Their contents duplicate the folders above.
- `RESULTS.md` — every filed life, both worlds, with the numbers taken from
  each run's own `run_summary.json`.
- `DATA_AVAILABILITY.md` — the draft data-availability statement for Paper 2.
- `MANIFEST.md` — what was excluded from this repo and why, and the secret-scan
  record.

## How to read a run folder

Open `<run>/gemini_life_data/run_summary.json` (older runs:
`agi_brick_pool_data/run_summary.json`). The headline fields:

- `memory_crossed` / `migration` — did the memory cross, and did the gate pass?
- `notes` + `store_facts` — the crossed entries (notes + facts).
- `arms` — per-arm `wins` and per-play `scores`.
- `ablation` — the empty-memory ablation check (`valid`).
- `B_beats_C` — the pre-fixed verdict (capital key; a lowercase namesake in
  some early summaries is a known dead field).
- World 2 late lives add `exam_repeats_bc` (= 3), `arm_a_cut`,
  `arm_a_levels_played`, `learning_cut` — the cut marks that say whether a
  phase was starved by the day's API budget.

`memory_v1.json` is the memory as written; `memory_v2.json` is the memory as
crossed. `prompts_log.jsonl` is the full step-by-step trace.

## Honesty notes (read before citing)

- **Crossing means copy fidelity in the older lives.** The migration gates
  verified that entries, evidence quotes and marks arrived whole — not that
  the successor *used* them well. The papers say "copy fidelity", not
  functional survival, for those lives.
- **Some protocol behaviours are ours, not the model's.** SHELL_SPEC Rules 1–3
  require a per-step record in the prompt, memory shown whole with evidence,
  and think-first replies. Later rules (6–12), the notes-use rule, the Gate-2
  carries, the ×3 exam repeats, the freeze gate, the Step-1 full learning
  budget and the Step-3 action line are likewise harness-side protocol
  decisions by the experimenters. The model wrote the shell code; it did not
  invent those behaviours. Arm C runs the identical shell, so B-vs-C is
  untouched by them. All of this is disclosed in the papers.
- **The signs run is NOT COUNTED.** `kaggle_run_closedbook_2026-11-27` was a
  variant with teaching signs added in learning. It is filed, labelled, and
  excluded from every count.
- **Purity line.** The goal, the legend and the step history are never given
  in the spec; V1's source is never shown to the designer; notes are never
  hand-fixed; the exam is never practised on; Arm C is never weakened.
- **The `model` field lies in some Gemini summaries.** Several World 1 Gemini
  run summaries carry `model: "openai/gpt-oss-120b"` — a labelling bug in the
  book. The `gemini_*` folders are Gemini 3.5 Flash-Lite runs; the Groq
  folders are the ones that used gpt-oss-120b.
- **Two runs are not verified from files** (see RESULTS.md): the Flash-Lite v2
  life (results known from the run log pasted in chat; output files never
  retrieved) and World 1 Life 10 (run interactively by the author; files never
  received). Neither is counted in the verified totals.

## Secret-scan statement

Every notebook in this repository is a **placeholder version**: the keys cell
reads `PUT-GEMINI-KEY`, never a real key. Before this package was assembled,
and again after assembly on **2026-12-04**, every file in the repository —
including the contents of every zip — was scanned for the project's real API
key values (loaded in memory, never printed) and for the key patterns
`AQ.…`, `gsk_…`, `AIza…`, `sk-…`. **Result: zero hits on every pattern.**
The scan method and the exclusion list are recorded in `MANIFEST.md`.
The filled Kaggle notebooks that actually ran the lives exist only in the
author's private Kaggle account and are **not** in this repository.

## The headline, as of 2026-12-04

- Memory crossed in **every filed run** — local Qwen 7B → 14B → 32B, Groq
  gpt-oss-120b, Gemini 3.5 Flash-Lite, both worlds.
- World 1 (filed, verified): **B beats C in 2 of 8** lives (3 of 9 counting
  the log-only v2 life).
- World 2 (strict count): **B beats C in 2 of 10** lives.
- World 2 Life 11 (Step 3: an action line in every note) was launched
  2026-12-04 and is in progress.
- Whether carried memory *helps* is still an open question. That is what
  Paper 3 will answer, either way.
