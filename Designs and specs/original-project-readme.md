# Does an Agent's Memory Survive Its Own Rewrite?

Experiment code for the self-rewrite / memory-migration study:
a small open-weight model plays a hidden-rule grid-world, writes its memory,
rewrites its own agent code (V2) plus a converter that migrates the memory,
and is then tested in four arms — A: V1 + own memory · B: V2 + migrated
memory · C: V2 + empty memory · D: human V2 + migrated memory.
Headline metrics: B−C performance gap, per-note memory survival rate,
crash rate of self-written code.

## Files
- `gridworld.py` — the game: 6 levels, 4 hidden rules (permuted key/door
  mapping, deadly ember + shield orb, portals, gem-sealed exit).
- `agents.py` — agent contract `create_agent(memory)`; a BFS planner
  (oracle / human-V2 stand-in) and `LLMAgent` (the model plays step by step).
- `harness.py` — episode runner + `check_generated_agent`, which smoke-tests
  generated code in a subprocess and classifies crashes
  (syntax / import / runtime / timeout / invalid_action / rule_violation).
- `prompts.md` — the four prompts (play, write memory, rewrite, converter).
- `test_gridworld.py` — validation that memory matters in this game.
- `colab_pilot.ipynb` — the Colab notebook: validation, model load
  (Qwen2.5-Coder-7B-Instruct, 4-bit), and the first LLM lineage.

## Validation result (2026-11-05)
`python3 test_gridworld.py` → oracle planner with the true rules wins 6/6
(mean score 95.8); the same planner with naive "empty-memory" assumptions
wins 0/6 (dies on ember in L2/L4/L6, stuck at permuted doors and gem-sealed
exits elsewhere). Crash checker verified: good file → ok, syntax-broken
file → "syntax", raising file → "runtime".

## Run the pilot
Open `colab_pilot.ipynb` in Colab (GPU runtime, T4), run top to bottom.
Phase 1 (learning): the model plays L1–L3 with up to 3 attempts each.
Phase 2: it writes its memory notes → `memory_v1.json`.
The notebook stops there; the rewrite/converter phases plug into the same
files next.
