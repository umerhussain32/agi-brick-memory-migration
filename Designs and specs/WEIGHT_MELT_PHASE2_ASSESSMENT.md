# Weight-melt (full maturing) proposal — assessment, 2026-11-11

Status: PROPOSAL ONLY. Not adopted. It conflicts with the user's own scope lock
of 2026-11-07 ("forget about this now, only do previous half maturing") and
needs an explicit user decision to revoke that lock.

## What the proposal says
Add weight training: V2 trains on V1's experiences (LoRA/QLoRA, PyTorch),
inherits weights + memory; V3 continues from V2; Groq is the reasoning mind;
an evaluator and a lineage manager track each generation. Approach 2 adds:
each generation also proposes/tests/selects its own training strategies.

## What is true in it
- Groq is inference only. It cannot train or return weights. Correct.
- QLoRA on a local open model is technically possible on Kaggle-class T4s
  (7B comfortable, 14B tight — the same memory wall as inference).
- Long-term, the user already agreed (2026-11-08/09): a true AGI must
  eventually melt learning into weights like a human; the notebook memory
  is the first half of that design, the melt is the second half.
  The user's own test for any melt: "it may melt — but it must prove
  it did not forget."

## Three problems as written
1. SPLIT BRAIN. The table makes Groq the mind and a *different* local open
   model the trainable brain. Then the mind that lived V1 is not the mind
   whose weights change. That breaks "of itself" — the same rule that
   forced one API mind for a whole life on 2026-11-10. Fix: ONE mind.
   Either the local model lives, writes, and trains (trainer = plumbing),
   or the API mind lives and there are no weights to inherit. Not both.
2. IT REOPENS WHAT THE USER CLOSED. On 2026-11-07 the user dropped
   weight-change/LoRA and locked scope to half-maturing. On 2026-11-08
   the user made the point themselves: full maturing where weights change
   from own wins/losses is the same mechanism as RL; only the operator
   differs. And melted weights make "not forgetting" uncheckable word by
   word — forgetting can be silent. Adopting this is a deliberate pivot,
   not a small fix.
3. IT DOES NOT FIX THE CURRENT FAILURE. Lineages 10 and 11 did not fail
   for lack of weight training. They failed on a wrong function call
   (_parse_grid(obs["grid"])) repeated 6 times even when the gate named
   the exact line. Training weights on game experiences does not teach
   that. Adding training now mixes a new variable into an unpassed test:
   if a trained V2 won, we could not tell whether memory crossing, the
   shell, or plain training on the test world's own trajectories did it.

## If the user revokes the lock, the minimum honest design
- One local mind for the whole lineage (no Groq in the loop).
- Arms: (A) V1 frozen + own memory · (B) V2 trained on own experiences +
  migrated memory · (C) V2 trained on own experiences + EMPTY memory ·
  (E) V2 trained on SHUFFLED/other experiences + migrated memory
  (controls for "any training helps") · (F) untrained V2 + migrated memory
  (= today's Arm B, keeps old and new comparable).
- Forgetting tests before/after training: old levels, general probes,
  and the memory notes re-checked word by word. A generation that gains
  the world and loses the notes FAILS.
- Held-out levels for the exam (never trained on), as always.
- Start with Approach 1 (fixed, human-set trainer = plumbing, like
  generate() today). Approach 2 (model designs its own training) is a
  later generation, the same way the shell's design was earned stepwise.
- Cost: training steps on the small experience set are cheap; the cost
  is the extra evaluation arms, not the LoRA run itself.

## Recommendation
Park this as Phase 2 (the melt), written down and ready. First close the
current question — one life where the model's own V2 actually uses the
crossed memory (API mind or 14B) — OR the user explicitly revokes the
2026-11-07 lock and pivots to full maturing knowing it is close to RL
and loses word-by-word forgetting checks. Both are the user's call.
