# Resume kit — memory-migration pilot, paused 2026-11-05

User left Colab at ~04:29 UTC (09:29 PKT) for ~5 hours, expecting to say
"I am back" at ~09:30 UTC / ~14:30 PKT. Free Colab will have killed the
session, so setup + model load (~8 min) must be re-run. Nothing else is lost
— except one file (see below).

## Verified present in this folder (checked 2026-11-05 06:31 UTC)

- `agents.py` — PATCHED version (contains `TILE_DESC`; the `importlib.reload`
  check printed `new version active: True` in the user's session).
- `memory_v1.json` — 10 notes (n1–n10), matches the file the user attached
  in chat. Do NOT hand-fix n8/n9: the corrupted key/door notes are data.
- `pilot_logs_v2.json` — learning phase v2: L1 won attempt 1 (80); L2 died
  x3 on ember (-53); L3 portal + gem, never reached exit (-75).
- `pilot_logs_v1.json` — round-1 logs (all 6 episodes failed; 1 of 4 rules
  evidenced). Kept as a pilot finding, not waste.
- `gridworld.py`, `harness.py`, `colab_pilot.ipynb`, `prompts.md` — originals.

## ⚠️ MISSING — agent_v2.py was never attached

Step 6a ran in Colab (reply 1,650 chars, code 1,145 chars, `create_agent`
present, no forbidden RULESET, syntax OK) but the user never attached
`agent_v2.py` / `agent_v2_raw.txt` before leaving, and no copy exists in
this workspace (searched 2026-11-05 06:31 UTC). So the exact lineage-1 V2
is gone. On return, **re-run the Step 6a cell** from the chat (same prompt,
temperature 0.7) to generate a fresh V2 — it will be a new dice roll, and
that must be recorded as such in the report. Then have the user attach
`agent_v2.py` immediately, before anything else.

## Resume order on return

1. Re-attach in chat: `agents.py`, `memory_v1.json`, `pilot_logs_v2.json`
   (user uploads them via Colab Files panel — Drive route does NOT work:
   user runs Colab under a different Gmail than the Drive account).
2. Catch-up cells: setup (T4 + pip install) → writefile cells for
   `gridworld.py` / `agents.py` / `harness.py` → model load
   (Qwen2.5-Coder-7B-Instruct 4-bit, ~6 min) → upload kit files.
3. Re-run Step 6a (rewrite), attach `agent_v2.py` at once, read the code
   before proceeding (1,145 chars last time — check it is a real planner,
   not a stub).
4. Step 6b — converter (cell drafted below).

## Step 6b — converter cell (draft, ready to paste)

Uses prompt 4 from `prompts.md`. Same `generate()` helper as Step 6a.

```python
import json, re

notes = json.load(open("memory_v1.json"))
v2_code = open("agent_v2.py").read()

CONVERT = """Below is (a) your memory file from V1 (a list of notes) and (b) the V2 agent
code you just wrote, which expects memory in a different internal format.

Write converter.py exposing convert(notes) -> the memory structure your V2
expects. Requirements:
- Every converted entry must carry "source_id" = the id of the V1 note it
  came from (this is how survival of each note is measured).
- If a note cannot be converted, include it as
  {"source_id": <id>, "dropped": true, "reason": "..."}.
- Standard library only. Code only, no explanation.

(a) V1 memory: """ + json.dumps(notes, indent=1) + """

(b) V2 code:
""" + v2_code

reply = generate(CONVERT, max_new_tokens=4096, temperature=0.7)
open("converter_raw.txt", "w").write(reply)
m = re.search(r"```(?:python)?\n(.*?)```", reply, re.S)
code = m.group(1) if m else reply
open("converter.py", "w").write(code)
print("reply chars:", len(reply), "| code chars:", len(code))
print("has convert:", "def convert" in code)
try:
    compile(code, "converter.py", "exec")
    print("syntax: OK")
except SyntaxError as e:
    print("syntax: FAILED ->", e)
```

Then validate (new cell): import converter, run `convert(notes)`, print
which source_ids survived vs dropped — that is the first survival-rate
number. Ask the user to attach `converter.py` + `converter_raw.txt` at once.
Only after that: arms A/B/C/D.
