# Does an Agent's Memory Survive Its Own Rewrite?

Experiment code for the self-rewrite / memory-migration study: a small
open-weight model (Qwen2.5-Coder-7B-Instruct, 4-bit, free Colab T4) plays a
hidden-rule grid-world, writes what it learned as memory notes, rewrites its
own agent code (V2) plus a converter that migrates the memory into V2, and is
then tested in four arms:

- **A** — V1 (the model itself, playing live) + its own notes. *Does the
  memory help the one who wrote it?*
- **B** — self-written V2 + migrated memory. *The main test: did the memory
  survive into the new self?*
- **C** — same self-written V2 + no memory. *The comparison: is migrated
  memory better than nothing? (B minus C is the value of the migration.)*
- **D** — human-written V2 + the same migrated memory as B. *If B fails,
  whose fault is it — the memory's journey, or the model's badly-written V2?*

Headline metrics: B−C performance gap, per-note memory survival rate, crash
rate of self-written code.

## Files

- `gridworld.py` — the game: 6 levels, 4 hidden rules (permuted key/door
  mapping, deadly ember + shield orb, portals, gem-sealed exit).
- `agents.py` — agent contract `create_agent(memory)`; a BFS planner
  (oracle / human-V2 stand-in) and `LLMAgent` (the model plays step by step).
- `harness.py` — episode runner + `check_generated_agent`, which smoke-tests
  generated code in a subprocess and classifies crashes
  (syntax / import / runtime / timeout / invalid_action / rule_violation).
- `human_v2.py` — the human-written V2 reader used for arm D. It extracts
  rules only from the converted memory's text fields; nothing about the
  world's hidden rules is baked in.
- `prompts.md` — the four prompts (play, write memory, rewrite, converter).
- `test_gridworld.py` — validation that memory matters in this game.
- `colab_pilot.ipynb` — the pilot notebook: validation, model load, first
  LLM lineage (lineage 1, run step by step).
- `colab_lineage.ipynb` — the one-click lineage runner for lineages 2+:
  learning → memory → arm A → rewrite → converter → `lineage_<id>.zip`.
  Upload to Colab, set a T4 GPU, set `LINEAGE_ID` in the CONFIG cell,
  Run all (~35–60 min).
- `evaluate_lineage.py` — reproduces arms B, C and D from a lineage folder
  (see below). No GPU, no model needed.
- `lineage_1/` — lineage 1's raw artifacts (the model's own `agent_v2.py`,
  `converter.py`, both memory files, the logs) plus `results.json`.

## Reproduce arms B, C and D (no GPU, no model)

Arms B, C and D contain no LLM — they only run the finished programs the
model produced against the same game code — so they are fully deterministic
and reproducible from the artifacts alone:

```
python evaluate_lineage.py lineage_1/
```

This writes `lineage_1/results.json` and prints one line per arm. Anyone
cloning this repo can regenerate that file and compare it with the committed
one; the paper's tables point at the repo, the repo proves the tables.

## Validation result (2026-11-05)

`python3 test_gridworld.py` → oracle planner with the true rules wins 6/6
(mean score 95.8); the same planner with naive "empty-memory" assumptions
wins 0/6 (dies on ember in L2/L4/L6, stuck at permuted doors and gem-sealed
exits elsewhere). Crash checker verified: good file → ok, syntax-broken
file → "syntax", raising file → "runtime".

## Lineage 1 results (2026-11-05)

| Test | Result |
|---|---|
| Learning (V1, no memory) | L1 won (+80), L2 died, L3 near-miss |
| A: V1 + its own notes | 0/3 (L1 −70, L2 −53, L3 −75) — memory's effect on its own author ≈ zero |
| B: self-written V2 + migrated memory | **Construction crash** (`KeyError: 'trigger'`) — never played |
| C: self-written V2 + empty memory | 0/6, mean −120 — waits forever |
| D: human V2 + migrated memory | 0/6, mean −84.67 — memory arrived as 10 tombstones |
| D-control (synthetic, labelled): human V2 + notes with content intact | 2/6, mean −44.17 — recovered the true door rule from the evidence fields |

Survival chain: 4 rules experienced → 10 notes written (2 true, 2 corrupted,
6 trivial) → V2's parser accepted 3 (trivial only) → converter kept **0/10**
(it uses `re.compile` without importing `re`; the rest failed its direction
check) → functional memory survival **0%**. The D-control shows the loss was
in the migration, not the reader: a careful reader that trusted the notes'
quoted evidence over their corrupted summaries won 2 levels from the same
notes.

## Disclosure (draft for the paper's acknowledgments)

> AI coding assistance was used for implementation and analysis tooling; the
> research idea, research questions, experimental decisions, and all
> experiment runs are the author's. The model under study is
> Qwen2.5-Coder-7B-Instruct; the assistant was not the subject of the
> experiment.
