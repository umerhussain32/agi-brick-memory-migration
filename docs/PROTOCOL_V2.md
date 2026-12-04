# Protocol v2 — Study 2: gated memory migration

**Status (2026-11-05): notebook built and verified locally; not yet run in Colab.**
Builder: `build_protocol_v2_notebook.py` → `colab_protocol_v2.ipynb`.
Checker: `migration_checks.py` (Gate 1 + Gate 2). Gate 3 reuses `harness.check_generated_agent`.

## Why Study 2 exists

Study 1 (lineages 1–4, 2026-11-05) measured the *ungated* chain:

| | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| Converter content survival | 0/10 | ~0/8 | 3/5 | **11/11** |
| Arm B (self-written V2 + migrated) | crash at birth | crash at birth | invalid actions (60) | crash in play (`UnboundLocalError: 'px'`) |
| Arm D (human V2 + migrated) | 0/6 | 0/6 | 1/6 | **2/6** |

Headline: **migration is possible but unreliable (1 complete success in 4), and the self-written V2 has 0 wins in 4 lineages with 3 different failure classes.** The user then asked to fix it so memory migrates *every time, not hoping* — that is Study 2.

## The three gates

The model still writes everything (notes, V2, converter). What changes: **nothing is accepted until a machine checks it**, and a failure goes back to the model with the checker's complaint, up to **3 repair rounds per gate**. A gate that exhausts its budget is **recorded as failed** in `gates.json` / `run_summary.json` — the lineage still completes arms A/B/C/D, so the gated rate stays comparable with Study 1 and no failure is silently discarded.

### Gate 1 — at writing: verbatim evidence quote
Every note must carry `evidence_quote`: one feedback sentence copied **exactly, word for word,** from the episode logs. Checked by `check_notes_evidence(notes, logs_text)` — a plain substring test against the same (truncated, 24 000-char) logs the model was shown. This kills the two note pathologies Study 1 measured: corrupted rules (lineage 1's n8/n9 contradicting their own evidence) and vague rules (lineage 2 naming no key or door), because a note's proof is now stapled to it and checkable.

Real feedback sentences a quote can copy, e.g. from `gridworld.py`: `"The b key opens the R door."`, `"The ember floor burns you. You die."`, `"The exit is sealed by a gem-shaped lock."`, `"A portal whisks you to another place."`

### Gate 2 — at conversion: lossless contract
`check_conversion(notes, converted)`: every V1 note must appear in the converted memory, not flagged dropped, with its `rule`, `evidence` **and** `evidence_quote` preserved verbatim. Back-test on Study 1 (run 2026-11-05, `python3 migration_checks.py`):

- lineage_1: **FAIL** — 0/10 preserved (all dropped)
- lineage_2: **FAIL** — 0/8 preserved (evidence deleted, values emptied)
- lineage_3: **FAIL** — 3/5 preserved (both door notes missing)
- lineage_4: **PASS** — 11/11 preserved

Every failure Study 1 suffered would have been caught at this gate, named per note, and sent back for repair.

### Gate 3 — at the handshake: one fixed format + joint smoke test
Study 1's V2 and converter were written against *different, model-invented* memory formats — hence `KeyError: 'trigger'` (lineages 1–2) and the other crashes. In v2 both prompts state **one fixed format, identically**:

> one entry per V1 note, in the same order, each exactly `{"source_id", "trigger", "rule", "evidence", "evidence_quote"}` — copies, no paraphrase, no dropped entries.

Then, before acceptance, the pair is tested **together**: `harness.check_generated_agent(agent_v2.py, converted_memory)` — V2 must construct from the converter's *actual* output and play a smoke episode with only valid actions. Pre-check (2026-11-05, local, no LLM): this check returns `invalid_action — 60 invalid actions` for lineage 3's V2 and `runtime — UnboundLocalError: 'px'` for lineage 4's V2, i.e. it catches exactly the two failure classes Study 1's V2s exhibited. If it fails, the repair round returns **both** files (V2 first, converter second) and Gate 2 is re-checked before Gate 3 is re-run, so a handshake fix cannot silently re-break conversion.

**Scope note — what the fixed format does and does not do.** Fixing the wire format is analogous to Study 1 already fixing the `create_agent(memory)` signature: the model still chooses *how* to parse the fields into a rule table and plan. It does not hand the model the rules. The human reader (arm D, frozen v1.2) is unchanged and reads the same field names (`trigger` / `rule` / `evidence`) it read in Study 1 — that is why the format keeps those names instead of inventing new ones; a renamed schema would have made arm D score 0 for a purely mechanical reason. This choice, and the reader freeze, must be disclosed in the paper's methods.

## What stays identical to Study 1 (so the comparison is fair)

- Same game (`gridworld.py`), same model (Qwen2.5-Coder-7B-Instruct, 4-bit, T4), same learning phase (temp 0.8, 3 attempts × L1–L3, 80 steps), same arm A (temp 0.2), same rewrite/converter temperatures (0.7), same arms B/C/D evaluation (`evaluate_lineage.py`, unchanged — it accepts any lineage folder, including `v2_lineage_<id>/`).
- The only prompt changes are the three gates above. That is the experimental contrast: **Study 1 = free migration, Study 2 = gated migration, same test.**

## How to run

1. Open `colab_protocol_v2.ipynb` in Colab, T4 GPU runtime.
2. Set `V2_LINEAGE_ID = 1` in the CONFIG cell, Runtime → Run all (~45–75 min; repair rounds add time).
3. Download `v2_lineage_1.zip` from the Files panel and send it to Muse.
4. Muse runs `python evaluate_lineage.py v2_lineage_1/` and updates the Study 2 scoreboard.

## How Study 2 will be judged

- **Gate pass rates** per gate (from `gates.json`, incl. repair rounds used) — the direct measure of "every time, not hoping".
- **Converter content survival** (same per-note measure as Study 1).
- **Arm B wins / crash rate** — the first test of H1 (migrated beats empty in the *self-written* V2) that Study 1 could never run, because no V2 survived long enough.
- **Arm D vs D-control** — should match whenever Gate 2 passes, as in lineage 4.

## Honest limit

Gates guarantee **no silent loss**: either the memory verifiably crosses and the pair verifiably runs, or the failure is caught, named, counted, and repaired within budget. They cannot make the model's code brilliant — a V2 that passes the smoke test can still play badly. That is what "every time" means in engineering, and it is exactly what Study 2 measures.

## Amendment (user's proposal, 2026-11-06): a persistent memory module

The user proposed giving the agent a LangChain-style memory module, and
combining a CV "eyes" front-end with the Qwen "mind". Recorded for the
improvement phase (after visual lineages 4-10 complete the baseline data;
the running experiment is NOT changed mid-stream).

Diagnosis it answers, from the ledger: the player is amnesiac — attempts
during learning start from zero (hence the identical step-3 ember death in
nearly every attempt of every lineage), and the player keeps no map (hence
the L3 wandering). The notes are also written from truncated raw logs at
the end, which is where writing corruption enters.

Design (memory module, model-agnostic, Qwen stays the mind):
- Episodic store: every step appends (position, action, feedback) to a
  persistent store that SURVIVES across attempts within a lineage.
- Fact distillate: after each attempt, hard events (deaths, door openings,
  pickups, portal jumps) are extracted as verbatim evidence lines — the
  store carries evidence, not summaries (Gate 1's principle, applied
  during play instead of only at note-writing).
- Visited map: the store maintains the set of visited tiles and known
  tile types, shown to the player each step (kills corridor circling).
- Notes are then written FROM the store, not from truncated logs.
- Across the rewrite, the store's schema is the single canonical memory
  format (Gate 3): V2 and the converter both read/write the module's
  format, and transport is the Gate 2 losslessness check on the store.

On CV eyes: perception is not a measured bottleneck (the agent receives
the grid exactly, as text). A vision front-end is a legitimate future
sense for richer/pixel worlds, but it is not part of this fix; the
experiment's core jobs (notes, V2 code, converter) are language/code
work that only the LLM mind can do.
