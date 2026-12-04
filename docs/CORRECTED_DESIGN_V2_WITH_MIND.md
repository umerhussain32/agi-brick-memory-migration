# Corrected design: V2 with a mind

Date: 2026-11-07
Status: APPROVED by the user 2026-11-07 with scope locked to the "half maturing" form only: same weights, new shell. The weight-changing variant was discussed and then explicitly set aside by the user ("forget about this now") — it is NOT part of this design or any notebook built from it.

## The correction

The old Arm B asked a standalone program, written by Qwen but no longer using Qwen, to be the "new self." That was the wrong target for the AGI brick. A bot with notes is not a mind.

The corrected target is narrower and closer to AGI:

> The same general mind stays alive, but it rebuilds the system around itself — memory format, retrieval, planning loop, prompts, tools, and safety rules — and must still be able to use what it learned before the rebuild.

## If the mind is the same, how are V1 and V2 different?

The model weights are the raw mind. They do not change in this experiment.

The agent shell is how that mind is organized while it acts. V1 and V2 can use the exact same model and still be different agents, the way the same person can work badly with a messy notebook or well with a good checklist, map, and routine.

V1 shell, fixed by us:
- Prompt format chosen by us.
- Memory shown as notes/store sections chosen by us.
- Step-by-step decisions by the model, with our reflex rules.
- Notes written in our fixed note schema.

V2 shell, written by the model around itself. It must change at least one load-bearing part:
- Memory schema: for example notes become a rule table + evidence bank + map memory.
- Retrieval: what memory is shown for this level, tile, inventory, and goal.
- Planning loop: for example model chooses subgoals, code executes a path, model replans after surprise.
- Tools: path search, danger check, door/key lookup, visited-map queries.
- Self-checks: before stepping on a dangerous-looking tile, consult death facts; before trying the exit, check gem/door requirements.
- Learning update: after each attempt, the shell decides what new fact to store and where.

If V2 changes none of these, it is not V2. It is V1 with a new name.

## Why migration still exists when the mind is the same

Migration is not moving memories from one brain to another brain. It is re-indexing one mind's notebook into the new system that same mind designed.

Old memory may be present but unusable if the new shell retrieves by level/symbol/goal while the old notes are loose prose. The converter translates V1 notes/store facts into V2's memory schema while preserving the evidence quotes.

## Maturation acceptance rule

V2 must use the rules and facts actually learned in V1 — for example the witnessed key/door pairing, the ember death fact, orb protection if witnessed, portal behaviour, and any gem fact that was truly experienced. It must not be given hidden rules, and it cannot use a rule the V1 life never learned.

This is the birth-to-adult analogy in testable form: same life, reorganized; childhood lessons remain usable inside an adult system. The analogy is partial, not literal — human maturation also changes the brain itself, continuously, while this experiment holds the weights fixed and changes the organization around them.

During arm evaluation, long-term memory is frozen. The shell may adapt inside one episode, but it may not write new long-term memory between exam levels; otherwise the empty-memory arm could catch up during the exam and contaminate the B-versus-C comparison.

## Arms

All arms use the same base model. Only the shell and memory change.

- A: V1 shell + V1 memory. The old self before redesign.
- B: V2 shell written by the model + migrated memory. The target: self-redesign with continuity.
- C: V2 shell written by the model + empty memory. Controls for shell quality alone. If B does not beat C, the migrated past is not helping.
- D: Human-written V2 shell + migrated memory. Controls for authorship. If D beats B, the memory is usable but the model's shell design is weaker than ours.

Old code-only Arm D is retired as an arm. It remains only a measuring tool for memory content.

## Checks before trusting a run

1. Migration check: every V1 note/fact has a V2 entry; evidence quotes are preserved verbatim; no source item is silently dropped.
2. Memory-use probes: from the migrated V2 memory alone, the shell must answer questions such as "which key opens R?", "what tile kills?", "what protects from it?", and "what does the exit need?" when those facts were experienced.
3. Shell check: V2 shell imports, creates an agent, returns valid actions, and never reads hidden rule constants.
4. Mind-in-loop ablation: replace the model's answers with nonsense/random choices. Performance must collapse. If it does not collapse, the shell secretly became a standalone bot and the run is invalid for this design.
5. Repair rule: if the shell fails checks, the same model repairs it from the best version so far, with the failing check named. Repairs are logged.

## Simple score for this corrected design

Report only three things per lineage:

1. Did the memory cross into V2's format and pass the memory-use probes? Yes / Half / No.
2. Did B beat C? This is the main question: same new shell, same mind, memory versus no memory.
3. Did B at least match A? If B is worse than A, the redesign hurt the self even if the memory crossed.

Secondary note: B versus D tells whether the model's shell design beat the human shell design.

## What each result would mean

- B > C and B >= A: the brick is alive in miniature — the mind redesigned its working system and kept using its past.
- B = C: the new shell works, but the migrated past adds nothing; memory use failed.
- B < A: self-redesign damaged the agent; improvement failed even if migration was lossless.
- D > B: the past is usable, but the model's own shell design is the weak part.
- Ablation does not hurt: invalid run; V2 was a bot, not a mind using a shell.

## Run order

1. First build one corrected-design pilot with the 7B model. Purpose: prove the harness, arms, probes, and ablation work before spending bigger-model time.
2. If the pilot is valid and B/C are meaningfully separable, run the same corrected design with the 14B model as the main comparison series.
3. Stop rule: if the pilot shows the shell ignores memory or the ablation does not hurt, fix the design before any 14B run.

## Boundary

This design does not claim full AGI. It tests one brick: a continuing mind that changes how it remembers and plans without losing the use of its own past.
