# Failure ledger — every lineage, why migration failed and why V2 could not stand

Simple counts only. One row per lineage. Updated as new lineages arrive.

| Series | Lineage | Notes written | Notes preserved | Why V2 could not stand / play | Good program won (migrated) | Good program won (original notes) |
|---|---|---|---|---|---|---|
| Study 1 | lineage 1 | 10 | 0 | crash at birth — KeyError: 'trigger' | 0 | 2 |
| Study 1 | lineage 2 | 8 | 0 | crash at birth — KeyError: 'trigger' | 0 | 2 |
| Study 1 | lineage 3 | 5 | 3 | plays, but answers invalid actions | 1 | 1 |
| Study 1 | lineage 4 | 11 | 11 | crashes during play (6 of 6 levels) | 2 | 2 |
| Visual | visual lineage 1 | 4 | 0 | crash at birth — KeyError: 'trigger' | 0 | 2 |
| Visual | visual lineage 2 | 8 | 8 | crash at birth — AttributeError: module 'gen_agent' has no attribute 'create_agent' | 1 | 1 |
| Visual | visual lineage 3 | 6 | 6 | crash at birth — KeyError: 'trigger' | 0 | 1 |
| Complete (module+gates) | complete lineage 1 | 3 | 3 | stands but does not walk — returns 'wait' 720 of 720 steps ('safe fallback' everywhere in its code); passed the old Gate 3 | 2 | 2 |
| Complete (module+gates) | complete lineage 2 | 4 | 4 | crash at birth — no create_agent; Gate 3 caught it, 3 repairs not enough (recorded failure) | 2 | 2 |
| Complete (module+gates) | complete lineage 3 | 5 | 5 | stands but does not walk — returns 'up' 720 of 720 steps (its fallback takes the first action in the list, forever); passed the old Gate 3 | 2 | 2 |
| Complete (module+gates, 5 attempts, Gate 3 + movement probe) | complete lineage 4 | 4 | 4 | crashes during play — its grid parser tries to read the wall row '###########' as a number (ValueError); Gate 3 caught it in every round, 3 repairs not enough (recorded failure) | 2 | 2 |
| Complete-2 (guided rewrite, win-probe Gate 3, BLUNT reflex — see note) | complete lineage 5 | 4 | 4 | repair oscillation at Gate 3 — round 1 no create_agent, round 2 agent missing attribute 'key_to_door', round 3 no create_agent again; whole-file repairs lose previous fixes; never stood | 2 | 2 |
| Complete-2 (state-aware reflex, best-so-far repairs) | complete lineage 6 | 6 | 6 | Gate 3 failed after repairs; the best candidate kept was a statue ('wait' 100%, 1 distinct cell) — everything else the model produced was worse; arms B/C sat at -120 on all levels | 1 | 2 |

Lineages so far: 13.

Complete lineage 6 learning is the project's first PERFECT learning life: L1 won attempt 1, L3 won attempt 1, and L2 — unwon in 12 previous lives — was WON on attempt 2 (score 93, 12 steps): attempt 1's death was recorded with its context, the reflex blocked the bare dive, the player fetched the shield orb, and the state-aware probe step let it cross carrying the orb. Arm A also won L2 (94) for the first time ever, plus L1. The reflex arc is complete: no memory (dies at step 3) -> warnings (dies at step 3) -> blunt reflex (survives, cannot cross) -> state-aware reflex (crosses and wins).
Complete lineage 6 also ends the D == D-control streak, by a SEAM, not a loss: Gates 1+2 passed (Gate 1 needed its first repair round of the series), every word crossed — but the door fact survived only inside the note's evidence_quote field, which the frozen human reader does not scan (its text fields are trigger/action/rule/evidence/matches). From the migrated memory the reader extracted the naive pairing R:r and lost L1 (-115); from the original notes (whose evidence field carried the full sentence) it extracted R:b and won (98). Three correct parts, one uncovered seam between them: note style x converter contract x reader fields.

Note on complete lineage 5: it ran with the BLUNT reflex module (its saved store has no death-context records, which the state-aware module always writes — the paste-in fix did not take effect in that session). Its learning life is the blunt reflex's portrait: L2 attempt 1 died (step 3, nothing recorded yet), attempts 2-5 NEVER died — survived all 80 steps, picked up the shield orb in every attempt, and produced the project's first true orb note ('it provides warmth protection', verbatim quote) — but never crossed, because the blunt reflex also blocks the shielded step (attempts 3 and 5 logged 69 and 71 waits, mostly at the fire's edge). Arm A scored its best result ever: 2 of 3 (won L1 and L3; on L2 it survived without crossing). The state-aware reflex (blocks only same-state repetitions; a newly carried item earns one probe step) remains UNTESTED in a real run.

V2 standing failures so far: crash at birth is the most common killer; then invalid actions; then crash during play; and (complete series) a NEW class — stands but does not walk (statue / one-action loop), invisible to the old handshake because 'wait' and wall-bumping are valid actions.
Migration failures so far: dropped by converter, emptied by converter, reshaped by converter, and (visual 3) preserved-but-unreadable shape. In the complete series migration did NOT fail at all: Gates 1+2 passed with 0 repairs in 4 of 4 lineages and the good program scored exactly its control score (2 of 6) in all 4 — the crossing is solved; the bottleneck moved entirely to the V2's playing.
Learning side of the complete series: L3 (the navigation level) was won during learning in 4 of 4 complete lineages, vs 1 of 7 in the earlier series — the memory module visibly helps there; in complete lineage 4 (first with 5 attempts) it fell on attempt 2 with the best L3 learning score yet (71, 34 steps). L2 still kills the player by diving in every attempt of every lineage — in complete lineage 4 that is 5 identical dives despite 5 attempts, death-tile warnings and 2 recorded death tiles: more attempts did not buy more imagination; the L2 bottleneck is the dive habit/foresight, not memory and not attempts.
Gate 3 strengthened 2026-11-07 in response: the handshake now includes a movement probe (the candidate must visit at least 6 distinct cells on L1 in 120 steps and may not repeat one action for more than 80% of steps); statues and one-action loops now fail with a complaint and enter the repair loop. Verified by fault injection.
