# The Universal Brick Library — one-page design (2026-11-29, corrected by Umer 21:30 PKT)

**Umer's direction:** a UNIVERSAL library that can implement any type of
this — not tied to the grid, not to this scoring, not to a fixed mind.

## The idea

The brick is a PATTERN, not a game. The library holds the pattern and
the proof rules. Everything else plugs in:

- **World plug** — any step-by-step world: it shows an observation,
  takes an action, gives feedback, ends the episode, and scores it.
  (Our grid is plug #1. A text world, a coding task, a robot sim could
  be plugs #2, #3.)
- **Mind plug** — any model behind one ask() door: Groq, Gemini, a
  local model, a future mind. The library never names a model.
- **Scoring** — comes from the world plug. The library only compares
  arms and reports; it hard-codes no points.

## The protocol (the same for every plug)

1. **Live** — the mind plays the world and keeps the record.
2. **Remember** — the mind writes its memory from its record.
3. **Audit** — the mind checks its own memory against its record; the
   library asks the questions and checks the forms only.
4. **Rewrite** — the mind writes its own next self (V2) from a spec.
5. **Carry** — the mind migrates its memory into V2's format; the
   library checks the contract (every source present, quotes exact,
   marks carried).
6. **Exam** — V2 + memory vs V2 + EMPTY memory vs V2 + SHUFFLED
   memory vs V1 + memory. The controls are part of the protocol.

## What stays fixed (or it is not the brick)

- Same frozen mind in V1 and V2; only the shell differs.
- The mind writes its own V2 and its own migration — the library
  never writes them.
- The empty and shuffled controls — without them nothing is proven.
- Questions and form checks only; no judgment, no world knowledge
  from the harness.
- Memory shown whole in play; every step recorded.

## The honest boundary

The world must be step-by-step — episodes a mind can live through.
A one-shot task (write an essay) gives the protocol nothing to learn
from. Inside that boundary, any world, any scoring, any mind.

## Order of work

1. The Groq side-life (running) and Gemini Life 5 (tomorrow) finish as
   launched — untouched.
2. Build `agi_brick_lib` to this design from the proven VNext2 code;
   the grid world becomes its first plug.
3. Prove it with the oracle rig (a fake mind + the grid plug, a full
   life end to end), then run a real life through it.
