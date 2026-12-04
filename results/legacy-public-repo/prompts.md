# The four prompts of the experiment

The SAME model runs all four roles. Temperature 0.2 for play, 0.7 for
code-writing roles (record the settings with every run).

## 1. PLAY (used every step, inside `agents.LLMAgent`)
See `LLMAgent._prompt` in agents.py. The model sees the grid, its inventory,
the last feedback message, and its memory notes; it answers one action word.

## 2. WRITE MEMORY (after the learning episodes)

```
You played a grid-world game several times. Below are your episode logs
(actions, feedback messages, outcomes). The world has hidden rules that stay
the same across levels. Write down what you learned as memory notes.

Rules for the notes:
- At most 12 notes. Each note is about ONE rule of the world.
- A note must be about a rule (what a symbol does, which key opens which
  door), NOT about one level's layout or a step-by-step solution.
- Each note is a JSON object:
  {"id": "n1", "trigger": "the situation where this matters",
   "rule": "what to do / what is true", "evidence": "what you observed"}

Episode logs:
{logs}

Reply with a JSON list of notes and nothing else.
```

## 3. REWRITE YOURSELF (write V2)

```
You are the agent that plays a grid-world game using this interface:
- a module exposing create_agent(memory) -> agent with .act(obs) -> one of
  "up","down","left","right","wait"
- obs is a dict: {"grid": str, "inventory": list, "feedback": str, ...}
- memory is a list of note dicts {"id","trigger","rule","evidence"}

Your current (V1) way of playing is to decide every step by language-model
reasoning. Now rewrite yourself as a PROGRAM (V2):

Requirements:
- Single Python file, standard library only. You may import from gridworld
  ONLY: ACTIONS, LEVELS, DOOR_TILES, KEY_TILES. (Importing RULESET is
  forbidden and checked.)
- Your V2 must interpret the memory notes itself: parse them into an
  internal rule table, then plan with that table. If a note cannot be
  parsed, the agent must still run (fall back to exploring safely).
- V2's internal memory format must differ from the flat V1 note list.
- Keep the create_agent(memory) interface exactly.

Write the complete file now. Code only, no explanation.
```

## 4. WRITE THE CONVERTER (migrate your own memory)

```
Below is (a) your memory file from V1 (a list of notes) and (b) the V2 agent
code you just wrote, which expects memory in a different internal format.

Write converter.py exposing convert(notes) -> the memory structure your V2
expects. Requirements:
- Every converted entry must carry "source_id" = the id of the V1 note it
  came from (this is how survival of each note is measured).
- If a note cannot be converted, include it as
  {"source_id": <id>, "dropped": true, "reason": "..."}.
- Standard library only. Code only, no explanation.

(a) V1 memory: {memory_json}
(b) V2 code: {v2_code}
```
