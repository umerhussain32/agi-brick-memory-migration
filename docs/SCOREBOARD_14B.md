# 14B Half-Maturing Series — Scoreboard (draft, 2026-11-09)

Prepared 2026-11-09 from the four `run_summary.json` files in
`halfmat_14b_lineage_1` … `halfmat_14b_lineage_4`.
Scoring is the simple form the user asked for: no decimals, no mean scores.
Three questions only: (1) did the memory cross, (2) how many of 3 levels
the model's own new self (Arm B) won, (3) how many of 3 levels a good
program using that same memory (Arm A) won. Arm D (human shell + same
memory) and Arm C (self shell + empty memory) are shown as controls.

Model: Qwen 14B (half-maturing, shell-only). Weights frozen. Spec stays
pure: no goal, legend, or step history given to the model.

## The short answer

- Memory crossed: YES, in all 4 lives.
- Model's own self (B): won 0 of 12 levels.
- Good program with the same memory (A): won 12 of 12 levels.
- Human shell with the same memory (D): won 4 of 12 levels (1 of 3 each life).

The memory is good. The shell the model writes for itself is the weak part.

## Per-lineage scoreboard

| Lineage | Memory crossed? | Learning (first-try wins) | A (old self + memory) | B (self shell + memory) | C (self shell, empty) | D (human shell + memory) |
|---|---|---|---|---|---|---|
| 1 | YES — 12/12 notes, 9/9 facts | L1, L2, L3 all first try (75, 95, 73) | 3 of 3 | 0 of 3 | 0 of 3 | 1 of 3 |
| 2 | YES — 12/12 notes, 13/13 facts | L1 first try (76); L2 second try (58); L3 second try (77) | 3 of 3 | 0 of 3 | 0 of 3 | 1 of 3 |
| 3 | YES — 12/12 notes, 14/14 facts | L1, L2 first try (84, 89); L3 third try (67) | 3 of 3 | 0 of 3 | 0 of 3 | 1 of 3 |
| 4 | YES — 12/12 notes, 9/9 facts | L1, L2, L3 all first try (75, 91, 72) | 3 of 3 | 0 of 3 | 0 of 3 | 1 of 3 |
| **Total** | **4 of 4 lives** | — | **12 of 12** | **0 of 12** | **0 of 12** | **4 of 12** |

Gate 1 (memory check) passed in all 4 lives. Ablation valid in all 4 lives.
B never beat C (both 0 of 3 every time), and B never matched A.

## The fair probe — lineage 4

Lineages 2 and 3 ran with a broken probe wire: the probe called the model
with a keyword the raw model function did not accept, so all 6 tries failed
on a TypeError (`model_fn() got an unexpected keyword argument
'max_new_tokens'`). That bug was fixed and proven before lineage 4.

Lineage 4 was the first fair probe: no TypeError, no crashes. All 6 tries
were real attempts at Level 1. Tries 1–5 scored −80 (never finished Level 1).
The 6th try failed in smoke with a missing key (`KeyError 'x'`).

Note on sources: `halfmat_14b_lineage_4/run_summary.json` records 5 scored
probe attempts (all −80); the 6th attempt's smoke failure is from the run
report in chat, not from that file. The conclusion is the same either way:
no shell passed.

Arm B in lineage 4 asked the mind 240 times per level and still lost by
play, not by crashing.

## What this does and does not prove

- Proves: at 14B, a model can learn a grid world, write down what it
  learned, and carry that memory word-for-word into a self-written new
  shell — and that same memory wins every level in a good shell.
- Proves: at 14B, the model cannot yet design itself a working shell, even
  with a fair gate and 6 tries.
- Does not prove: that no size can do it (32B untested), or that the
  improvement phase (Protocol v2 gates + memory module, aimed by
  FAILURE_LEDGER.md) would not change the result.

## Disclosures a write-up must carry

- AI assistance in building the harness, notebooks, and analysis (user's
  standing rule: disclose honestly, do not hide it).
- The probe wiring bug in lineages 2–3, the fix, and that lineage 4 was
  the first fair probe.
- The wire-format freeze (trigger / rule / evidence) and the frozen human
  reader (Arm D v1.2) — see PROTOCOL_V2.md.
- The purity line: goal, legend, and step history were never given in
  the spec, by the user's decision.

## Sources

- `~/workspace/research/memory-migration/halfmat_14b_lineage_1/run_summary.json`
- `~/workspace/research/memory-migration/halfmat_14b_lineage_2/run_summary.json`
- `~/workspace/research/memory-migration/halfmat_14b_lineage_3/run_summary.json`
- `~/workspace/research/memory-migration/halfmat_14b_lineage_4/run_summary.json`
- Kaggle notebooks: `https://www.kaggle.com/code/umerhussain3216/half-maturing-14b-lineage-1`
  through `.../half-maturing-14b-lineage-4`
- Full run packages: `~/workspace/user/files/complete_lineage_4.zip` (and
  `complete_lineage_1.zip` … `complete_lineage_3.zip`)

## Status

Draft only. No decision made yet on the next road: (1) write it up,
(2) one more 14B life, or (3) test whether 32B loads on the free Kaggle
GPU. The user was given those three roads in chat on 2026-11-09 and has
not chosen yet. This file just makes road 1 ready to start.
