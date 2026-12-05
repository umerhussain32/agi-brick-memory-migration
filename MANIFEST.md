# MANIFEST — what is NOT in this repository, and the secret scan

This package was assembled on 2026-12-04 from the experiment's working
tree. Everything was copied except the items below. Nothing else was
removed, edited, or re-typed: run folders are byte-for-byte copies of the
filed downloads (minus the excluded credential files, of which the run
folders contained none).

## Excluded — credentials (absolute)

| Item | Reason |
|---|---|
| `groq_life/gemini_keys.json` | The project's Gemini API keys. Never published. |
| `groq_life/keys.json` | The project's Groq API keys. Never published. |
| `improve_test/keys.json` | Copy of the Groq keys inside a rig test folder. Excluded by name wherever found. |
| `improve2_build/round2_test/keys.json` | Same — rig fixture copy. |
| `improve2_build/round2_fresh_test/keys.json` | Same — rig fixture copy. |
| Any `gemini_keys.json` inside run downloads | The Kaggle runs wrote the keys file into their output; the run watchers deleted it unopened at filing time, so no run folder in this repo ever contained one. The exclusion rule was applied by name across the whole tree regardless. |

The placeholder counterparts (`gemini_keys.json.example`,
`keys.json.example`) contain no real keys and are included in `Shared code/`.

## Excluded — the filled snapshot

| Item | Reason |
|---|---|
| `kaggle_runs/kaggle_live_attempt_2026-11-17/notebook_snapshot.ipynb` | A snapshot of a **filled** notebook (real keys embedded in its keys cell). It was the only file in its folder, so the folder itself is absent from this repo. This is the one notebook in the project's history that must never be published in this form. |

## Excluded — machine artefacts (not evidence)

| Item | Reason |
|---|---|
| `groq_life/.venv/` (~295 MB) | The local Python virtual environment used to run the rigs. Software, not data. |
| All `__pycache__/` folders and `*.pyc` files | Compiled bytecode caches; the `.py` sources are all included. |

## Large files

No file in the source tree exceeds 50 MB, so nothing is represented by a
manifest entry instead of its content. The largest single file is
`Lives by model/Gemini Flash-Lite/World 2 Life 10/Result/gemini_life_data/prompts_log.jsonl`
(16.4 MB), included in full.

## Present in the sources but not separately copied

- The zip archives in `Old packages/` duplicate folder content already in the
  repo (they were the share packages of their day); they are included as
  artefacts, and their contents were scanned like everything else.

## Secret scan — the gate record

Performed 2026-12-04, after assembly, over **every file in this
repository including the contents of every zip**:

- Method: the project's real key values (19 keys across the Gemini and
  Groq pools) were loaded in memory from the two keys files — never
  printed, never written anywhere — and every file's bytes were searched
  for those exact strings; in parallel, every file was pattern-scanned
  for `AQ\.[A-Za-z0-9_-]{10,}`, `gsk_[A-Za-z0-9]{10,}`,
  `AIza[A-Za-z0-9_-]{10,}`, and `sk-[A-Za-z0-9]{20,}`.
- **Result: 0 exact-key hits; 0 hits on every pattern.**
- All 61 notebooks in the repo were additionally validated with nbformat
  (0 invalid); the Kaggle books carry the `PUT-GEMINI-KEY` placeholder
  cell, as built.

The filled notebooks that actually ran the Gemini lives exist only in the
author's private Kaggle account. They are not, and must never be, in this
repository.

## Restructure — 2026-12-05 (simple layout)

The repo was re-arranged into the layout the author asked for: one top
folder, `Lives by model`, with one folder per model (Qwen 7B, Qwen 14B,
Qwen 32B, Groq 120B, Gemini Flash-Lite), one folder per life inside it,
and inside every life exactly two folders — `Code` (the book that ran
it) and `Result` (that run's own files). Everything else sits at the
root: `Shared code`, `Designs and specs`, `Papers`, `Old packages`.

- Nothing was dropped. The move was verified by file hashes: every one
  of the 2,144 files of the old layout is present in the new tree.
- Where one book ran several lives, a copy sits in each life's `Code`
  folder with a `note.txt` saying the book was shared (35 such copies).
  43 `note.txt` files were added in total, each saying plainly what is
  known — including the two lives whose result files were never
  received (World 1 Flash-Lite v2, World 1 Life 10), whose `Result`
  folders hold only that note.
- Filed at the same time, from the working tree: the World 2 Life 11
  run folder (57 files) and the World 2 Life 12 run folder (40 files);
  29 `__pycache__` bytecode files inside those two folders were removed
  per the exclusion rule above. Also filed: the World 2 Life 12 resume
  book (its `Result` folder holds a note: the resume had not run yet),
  and the Life 12 resume builder and rig (`Shared code/`).
- Final count after the restructure: 2,293 files.

## Secret scan — re-run on the new layout, 2026-12-05

Same method as the 2026-12-04 scan: the 19 real key values loaded in
memory only, every file searched for the exact strings, plus the four
key patterns (`AQ\.`, `gsk_`, `AIza`, `sk-`), including the contents of
every zip in `Old packages/`.

- **Result: 0 exact-key hits; 0 hits on every pattern.**
