# Step 3 — An action line in every note (spec, 2026-12-04)

**Decision:** Umer, 2026-12-03. Of the three B-beats-C steps, build them one
by one in his order — Step 1 first (done, Life 10), then Step 3 (this one),
then Step 2 (the shell must win practice levels). Built into the World 2
VNext2 book on 2026-12-04. First life on it: Life 11 (launched 2026-12-04,
with Step 1 still in).

## The finding it answers

The diagnosis of all 17 filed lives (2026-12-03) found memory present and
cited in play, yet not steering it: World 2 Life 8's B cited its entries in
456 of 456 replies and scored 0 of 9; Life 7's B held the shield orb with a
perfect orb note and still wandered 40 steps. A rule can be admired and
ignored. Step 3 changes the FORM of a note: alongside its lesson, every note
must carry one order the future self can obey.

## What changes

One patch: `patch_action_line` in `vnext_patches.py`, applied by
`build_gemini_vnext2_notebook.py` to `agi_brick_groq.py` at build time
(groq_life itself is never touched). Three seams, all in the notes/migration
phases:

1. **The notes contract (phase_notes).** Each note gains an `"action"`
   field: one order the mind writes for its future self, in the form
   "when you see X, do Y". The prompt says plainly what it is for: a fact
   can be admired and ignored; an order is built to be followed.
2. **Gate 1 (phase_notes keep/drop).** A note is kept only if its action
   line is present and begins with "when" (the ordered form). A note
   without one is dropped and named in the complaint, exactly like a note
   whose evidence quote is not verbatim today. The kept note stores its
   action line as a field of the note.
3. **Gate 2 (check_migration) + the migration contract.** A note's action
   line must appear WORD FOR WORD in its crossed memory_v2 entry — the
   same carry check that already guards the evidence quote, the audit
   mark, and the words "use not seen". The migration prompt's contract
   states the requirement, so the mind designs its format knowing the
   line must cross.

Every check is FORM ONLY: the harness verifies the line is present, in
form, and carried — it never reads, judges, or edits what the line says.
The words of every action line are the mind's own.

## What does NOT change

- The world, its rules, its maps, and learning (Step 1's full attempt
  budget stays in, untouched by this patch).
- The exam: silent feedback, 40-step clock, L1–L3, B/C at 3 plays per
  level, A/D/E at one play per level. Arm C is untouched in every way.
- The audit, the shell spec and its gates, the probe, the ladder, the
  arms, the ablation, the summary. The strict World 2 count continues —
  this is a protocol form change between lives, not a test change.

## Disclosure note (for the papers)

Step 3 is a protocol form change made by us, the designers — the mind did
not invent the action-line requirement, any more than it invented
SHELL_SPEC Rules 1–3 (the per-step record, memory shown whole, think-first
replies). It joins that same honesty family and must be disclosed in the
papers the same way: we set the form of the memory; every word inside the
form — lesson, evidence, and now the order — is written by the mind, from
its own lived record, and checked only for presence and carry. Arm C runs
the identical shell with empty memory, so the B-vs-C comparison is
untouched by the change.

## Purity note

Notes/migration-side only. No signs are added to the world; the goal, the
legend and the step history are still NOT given in any spec; no memory
content is hand-written or hand-fixed; C is not weakened; the exam is not
practised. Whether the mind writes true orders, and whether its future self
obeys them, remains the mind's own work and the exam's own verdict.

## Expected cost

Negligible in calls: the notes and migration prompts grow slightly; the
complaint rounds already exist. No change to the one-life-per-Pacific-day
rule.

## Proof (all run 2026-12-04, before launch)

1. **Book rig** (`test_gemini_vnext2_notebook.py`, venv python): FULL PASS —
   the whole book executed end to end with the oracle transport, no cell
   errors; memory crossed, Arm A 3/3, Arm B 9/9, ablation valid, L5
   learned, audit/ladder/check-plays/export all asserted, no keys in log
   or zip. (Oracle = plumbing proof only, never a result.)
2. **Direct check on the rig's own output files:** the stub-written
   memory_v1 holds 9 notes, **9 of 9 carry an action line**; the crossed
   memory_v2 (74 entries) carries every action line word for word,
   **9 of 9**.
3. **Gate 2 negative check** (against the rig's written module): an entry
   carrying the action line passes check_migration; the same entry with
   the line dropped fails with "its action line was not carried into its
   entry". The check fires, not just exists.

**Stub note (test-side only):** the FakeMind's prepared answers could not
produce action lines, so its notes answer was extended to write one per
note and its migrate answer to carry it into the entry — the same
prepared-answer pattern it already used for quotes and marks. The book's
checks were not weakened in any way; the stub was taught the new form so
the form could be exercised.

Book: `AGI_Brick_Life_GEMINI_WORLD2_VNEXT2_on_Kaggle.ipynb` — 46 cells,
193,214 bytes. Build markers assert the contract field, the Gate 1 form
check, the stored field, the Gate 2 complaint text, and the migration
contract line are all present in the embed.
