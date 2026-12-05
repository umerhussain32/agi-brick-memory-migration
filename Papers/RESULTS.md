# RESULTS — every filed life, from its own files

Every number below was read from that run's own `run_summary.json` (and
`arms.json` where present) inside its life folder under `Lives by model/`. Wins are
levels won; scores are the per-play scores in play order. "Crossed" is
notes + store facts that passed the migration gate. Rows that could **not**
be verified from files are marked ⚠ and are excluded from the verified
totals.

Scoring: −1/step, +5 pickup, +100 win, −50 death. World 1 exam clock 80 in
the early books; World 2 exam clock 40, silent feedback. From World 2
Life 8, arms B and C play each level 3× (wins of 9); A/D/E stay of 3.

---

## Era 0 — the pre-exam lineages (local models, Nov 2026)

Thirteen standalone lineages (Qwen 7B, then the half-maturing series on
14B and one on 32B) proved the crossing and broke everything else first:
the earliest converters dropped, emptied or reshaped entries (that failure
built the gates), and the model-written V2 shells crashed or stood still —
**across the 13 `FAILURE_LEDGER` lineages, Arm B's ancestors won 0 levels,
and 0 of 27 played levels in the 14B exam series** (see
`Designs and specs/FAILURE_LEDGER.md`).

The half-maturing pilot summaries filed under the Qwen 14B lineage
folders (each lineage's `Result/Selfrun work*` folder) record, per lineage (simple score as
filed: [wins, total score]):

| Lineage | Mind | Crossed | Ablation valid | A | B | C | D | B beats C |
|---|---|---|---|---|---|---|---|---|
| 1 (pilot) | 14B | YES | YES | 3, 289 | 3, 289 | 3, 289 | 3, 289 | NO (tie) |
| 2 (pilot) | 14B | YES | YES | 3, 289 | 0, −240 | 0, −240 | 3, 289 | NO |
| 2 (rerun ×2) | 14B | YES | YES | 3, 289 | 3, 289 | 3, 289 | 3, 289 | NO (tie) |
| 4 (pilot) | 14B | YES | YES | 3, 289 | 3, 289 | 3, 289 | 3, 289 | NO (tie) |
| 5 (v2) | 14B | YES | YES | 3, 289 | 3, 289 | 3, 289 | 3, 289 | NO (tie) |
| 6 (v3) | 14B | YES | YES | 3, 289 | 3, 289 | 3, 289 | 3, 289 | NO (tie) |
| 6 (v3, second run) | 14B | YES | YES | 3, 289 | 0, −240 | 0, −240 | 3, 289 | NO |
| 6 (resumed) | 14B | YES | YES | 3, 242 | 0, −240 | 0, −240 | 3, 289 | NO |
| 7 (v4, resumed) | 14B | YES | YES | 2, 89 | 0, −240 | 0, −240 | 3, 289 | NO |
| 8 (v5, resumed) | 14B | YES | YES | 3, 220 | 3, 289 | 3, 289 | 3, 289 | NO (tie) |
| 9 (v6) | 14B | YES | NO | 3, 289 | never played (shell failed smoke) | never played | 3, 289 | NO |
| 10 (v7) | 14B | YES | NO | 3, 289 | never played (shell failed smoke) | never played | 3, 289 | NO |
| 11 (v7) | 14B | YES | NO | 3, 289 | never played (shell failed smoke) | never played | 3, 289 | NO |
| 12 (v7) | 32B | YES | NO | 3, 289 | never played (shell failed smoke) | never played | 3, 289 | NO |

Note the era's trap, visible in the files: in several pilots B, C and D
post identical totals — the arms were not yet separated by a working exam.
The ledger's harsher headline (0 level wins for B's ancestors across the
13 ledger lineages) covers the standalone lineages outside these pilots.
A 2026-11-11 micro-test also found memory content made no difference in
30/30 identical trials. This era is why the exam exists.

---

## World 1 — filed exam lives (feedback on)

| Life | Date | Mind / route | Crossed | A | B | C | D | Ablation | B beats C |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-11-14/15 | Groq gpt-oss-120b, local | YES (10+10) | 3 [97, 97, 63] | 2 [51, 93, −80] | 1 [81, −59, −80] | 0 | valid | **YES** |
| 2 | 2026-11-20 | Kaggle PHASES | YES (8+10) | 3 [98, 94, 59] | 1 [−70, 97, −80] | 0 [−70, −53, −80] | 1 [48, −52, −80] | valid | **YES** |
| 3 | 2026-11-19 | Kaggle PHASES | YES (10+10) | 3 [94, 95, 48] | 0 [−70, −75, −80] | 1 [69, −54, −80] | 0 | valid | NO (probe failed all tries) |
| Improved R1 | 2026-11-24 | Groq | YES (10+15) | 3 [98, 95, 66] | — | — | — | valid | exam never ran (probe failed; budget died in practice) |
| Improved R2 | 2026-11-25 | Groq | YES (10+15) | 2 [98, 97, −75] | — | — | — | valid | exam never ran (probe failed, token cap) |
| 4 (guarded) | 2026-11-26 | Groq | YES (9+10) | 3 [98, 97, 88] | 0 [−75, −60, −75] | 1 [−70, 71, −75] | 1 [78, −55, −80] | valid | NO (probe failed all tries) |
| Flash-Lite v2 ⚠ | 2026-11-26 | Gemini Flash-Lite, Kaggle v2 | YES (8+9) | 3 | 3 | 1 | ? | ? | YES — ⚠ from the run log pasted in chat; **output files never retrieved, not verified** |
| Flash-Lite v3 | 2026-11-26 | Gemini Flash-Lite | YES (9+9) | 3 [98, 97, 40] | 2 [89, 97, −80] | 2 [76, 69, −80] | 1 [95, −54, −80] | valid | NO (tie) |
| 7 | 2026-11-26 | Gemini Flash-Lite, kernel v4 | YES (10+9) | 3 [98, 97, 78] | 2 [39, 83, −80] | 2 [31, 41, −80] | 1 | valid | NO (tie) |
| 8 | 2026-11-26 | Gemini Flash-Lite, life-b v1 | YES (9+9) | 3 [98, 97, 62] | 2 [87, −75, 77] | 3 [85, 90, 88] | 2 | valid | NO |
| 9 | 2026-11-27 | Gemini Flash-Lite, IMPROVED v3 | YES (9+13) | 3 [98, 89, 59] | 3 [94, 95, 30] | 3 [37, 95, 31] | 2 [96, 97, −80] | valid | NO (tie) |
| 10 ⚠ | 2026-11-27 | Gemini Flash-Lite, interactive | ? | ? | ? | ? | ? | ? | ⚠ run by the author interactively; reported check plays only; **files never received — not verified, not counted** |

**World 1 totals (verified from files, 8 exam lives):** B beats C **YES 2**,
NO 6 (3 of them ties). B level wins **12 of 24**, C **13 of 24**, A 24 of 24.
Counting the ⚠ log-only v2 life: YES 3 of 9; B 15, C 14.

Folders (under `Lives by model/`): Life 1 → `Groq 120B/World 1 Life 1/Result/`;
Lives 2, 3 → `Groq 120B/World 1 Life 2/Result/`, `Groq 120B/World 1 Life 3/Result/`;
Improved R1/R2 → `Groq 120B/Improved Round 1 (exam never ran)/Result/`,
`Groq 120B/Improved Round 2 (exam never ran)/Result/`; Life 4 →
`Groq 120B/World 1 Life 4/Result/`; v3 → `Gemini Flash-Lite/World 1 Flash-Lite v3/Result/`;
Life 7 → `Gemini Flash-Lite/World 1 Life 7/Result/`; Life 8 →
`Gemini Flash-Lite/World 1 Life 8/Result/`; Life 9 →
`Gemini Flash-Lite/World 1 Life 9/Result/`.

---

## World 2 — the closed-book exam (silent; Gemini 3.5 Flash-Lite)

| Life | Date | Crossed | A (of 3) | B | C | D (of 3) | E (of 3) | Ablation | B beats C |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-11-28 | YES (10+13) | 3 [92, 77, 68] | 2 [70, 84, −40] | 3 [84, 95, 73] | 1 | 2 | valid | NO |
| 2 | 2026-11-28 | YES (6+4) | — (never ran; day budget starved the run) | 1 [−35, 73, −40] | 2 [−30, 84, 91] | 2 | 2 | valid | NO — weak reading: learning played L1 only |
| 3 | 2026-11-29 | YES (10+16) | — (never ran) | 2 [90, 97, −40] | 1 [−35, 79, −40] | 1 | 2 | valid | **YES** |
| 4 (original) | 2026-11-29 | state saved, no summary | — | — | — | — | — | — | FAILED pre-exam (probe never passed; 429s stopped Phase 5) |
| 4 (resumed) | 2026-11-30 | YES (8+9, carried) | 3 [98, 97, 78] | 1 [−30, 85, −40] | 2 [82, −55, 75] | 0 | 1 | valid | NO |
| 5 | 2026-12-01 | YES (8+13) | 3 [98, 95, 66] | 2 [75, 86, −40] | 2 [70, 87, −40] | 1 | 2 | valid | NO (tie) |
| 6 | 2026-12-01 | YES (10+13) | cut mid-play (no scores saved) | 2 [82, 97, −40] | 0 [−30, −35, −40] | 2 | 2 | valid | **YES** |
| 7 | 2026-12-01 | YES (9+9) | CUT at 0 (same-day second life; day budget spent) | 1 [70, −35, −40] | 1 [70, −54, −40] | 1 | 1 | valid | NO (tie) — learning also cut (L5 never played) |
| 8 | 2026-12-02 | YES (8+13) | 2 [98, 95, −35] | 0 of 9 | 0 of 9 | 1 | 0 | valid | NO (0–0 tie — the accepted shell froze; both arms share it) |
| 9 (original) | 2026-12-02 | YES (7+13) | 2 [98, 83, −35] | — | — | — | — | valid | exam never ran (day budget ended before Phase 6) |
| 9 (resumed) | 2026-12-03 | YES (carried) | 2 (carried) | 1 of 9 | 3 of 9 | 1 | 0 | valid | NO |
| 10 (original) | 2026-12-03 | YES (6+59) | 3 [98, 97, 72] | 3 of 9 | — | — | — | valid | stopped cleanly after Arm B (day budget spent mid-exam); Step-1 life: learning played the full 5-attempt budget per level |
| 10 (resumed, final) | 2026-12-04 | YES (carried) | 3 (carried) | 3 of 9 (carried) | 7 of 9 [82, 78, 85, 68, −55, 89, −40, 75, 70] | 1 [−35, 97, −40] | 0 | valid | NO |
| 11 | launched 2026-12-04 | — | — | — | — | — | — | — | **IN PROGRESS** at build time (Step-3 life: an action line in every note); no run folder filed yet |

**World 2 strict count: B beats C — YES 2 of 10 lives** (Lives 3 and 6).
Level wins, Lives 1–9: B 12, C 14 (of 39 plays each). With Life 10: B 15,
C 21 (of 48 plays each). Memory crossed in **10 of 10** lives. B has never
won L3 in World 2 (0 of 13 plays in Lives 1–9; 0 of 3 in Life 10) — the
gem's use appears in no life's memory ("use not seen"), because the
winning learning path always takes the gem before ever testing the sealed
exit. See `Papers/B-FAILURE-DIAGNOSIS-2026-12-03.md`.

Folders: `Lives by model/Gemini Flash-Lite/World 2 Life N/Result/` for
each life N (resumes under `World 2 Life N (resume)/Result/`).

---

## Side runs — filed, NOT COUNTED

| Run | Date | Crossed | Result | Why not counted |
|---|---|---|---|---|
| Signs run | 2026-11-27 | YES (10+13) | A 3 [98, 95, 80] · B 3 [45, 73, 84] · C 3 [49, 87, 27] · D 2 | Teaching signs were added in learning — help the purity line forbids. Folder: `Lives by model/Gemini Flash-Lite/World 2 Signs Run (not counted)/Result/` |
| Groq World 2 side-life | 2026-11-29/30 | YES (13+15) | A 2 [90, 97, −35]; exam never ran (probe failed 9 tries, shell token cap) | Different mind/door (Groq gpt-oss-120b) run as a side test of the World 2 book. Folder: `Lives by model/Groq 120B/World 2 Side Run (not counted)/Result/` |

## Attempts with no filed exam

- `Lives by model/Groq 120B/World 1 Life 1 (Kaggle try)/Result/` — run log + results.zip only.
- `kaggle_live_attempt_2026-11-17/` — held only a filled notebook snapshot;
  excluded from this repo (see MANIFEST.md).
- `Lives by model/Gemini Flash-Lite/World 1 local try (never finished)/Result/` — a partial local Gemini
  run (learning logs only, 33 calls, 2026-11-26), never completed.
- The v6 smoke-test work folder (inside `Lives by model/Qwen 14B/Lineage 9/Result/`),
  the 32B load test (`Lives by model/Qwen 32B/Load test (not a life)/`), and the
  memory-use self-test work (`Lives by model/Qwen 14B/Memory-use micro-test/Result/`)
  — rig and load-test work folders, filed as-is.
