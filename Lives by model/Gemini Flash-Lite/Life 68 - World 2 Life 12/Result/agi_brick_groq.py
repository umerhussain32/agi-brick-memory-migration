"""AGI Brick — one full life on a Groq mind (LangChain), half-maturing design.

The same Groq model is the mind for the WHOLE life: it learns in V1,
writes the memory notes, designs the V2 memory format and migrates the
memory, writes its own V2 shell, and plays inside that shell.
Weights are frozen. Improvement = self-written shell + migrated memory.
Arms: A = V1 + own memory | B = V2 shell + migrated memory |
      C = V2 shell + EMPTY memory (B must beat C) | D = human shell + migrated memory.

Groq limits are handled fully: per-minute pacing, a persisted daily
call/token budget (usage.json), 429 backoff, and phase-by-phase saving,
so when the daily budget ends the script stops cleanly and running it
again tomorrow RESUMES where it stopped. No Kaggle GPU is used at all.

Run:  cp .env.example .env   (put your GROQ_API_KEY there)
      pip install -r requirements.txt
      python agi_brick_groq.py
"""
import argparse, ast, copy, hashlib, importlib.util, json, os, re, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gridworld import ACTIONS, GridWorld
from agents import LLMAgent, _parse_grid
from memory_agent import MemoryStore, MemoryAgent

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

# ---------------------------------------------------------------- config
MODEL = os.getenv("AGI_BRICK_MODEL", "openai/gpt-oss-120b")
OUT = Path(os.getenv("AGI_BRICK_OUT", "agi_brick_groq_data"))
# Groq free tier per model (Nov 2026, secondary sources): ~1,000 requests/day
# and ~200,000 tokens/day. We budget a little UNDER both, per UTC day.
DAILY_CALL_CAP = int(os.getenv("AGI_BRICK_DAILY_CALLS", "950"))
DAILY_TOKEN_CAP = int(os.getenv("AGI_BRICK_DAILY_TOKENS", "190000"))
MIN_INTERVAL = float(os.getenv("AGI_BRICK_MIN_INTERVAL", "2.4"))  # ~25 req/min
LEVELS = ["L1", "L2", "L3"]
LEARN_ATTEMPTS = 5
LEARN_STEPS = 120
ARM_STEPS = 40  # World 2 VNext exam clock: oracle direct routes L1 12 / L2 8 / L3 11 steps; 40 = ~3x the longest, half the old clock
EMPTY_MEMV2 = {"format_notes": "empty memory", "entries": []}


class BudgetExhausted(Exception):
    """Today's Groq budget is used up. State is saved; rerun tomorrow."""


# ---------------------------------------------------------------- the mind
class GroqMind:
    """One LangChain ChatGroq model + full limit/budget handling."""

    def __init__(self, out=OUT):
        self.out = Path(out)
        self.out.mkdir(parents=True, exist_ok=True)
        self._llm = None
        self.calls = 0
        self.default_tag = "step"
        self._last = 0.0
        self.usage_file = self.out / "usage.json"
        self.usage = json.loads(self.usage_file.read_text()) if self.usage_file.exists() else {}

    def _today(self):
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def _day(self):
        return self.usage.setdefault(self._today(), {"calls": 0, "tokens": 0})

    def _save_usage(self):
        self.usage_file.write_text(json.dumps(self.usage, indent=1))

    def _client(self, max_tokens, temperature):
        from langchain_groq import ChatGroq
        if not os.getenv("GROQ_API_KEY"):
            raise RuntimeError("GROQ_API_KEY is not set. Copy .env.example to .env and put your key there.")
        base = ChatGroq(model=MODEL, temperature=temperature, max_tokens=max_tokens)
        return base

    def ask(self, prompt, tag="step", max_tokens=160, temperature=0.1):
        day = self._day()
        est = len(prompt) // 4 + max_tokens
        if day["calls"] >= DAILY_CALL_CAP or day["tokens"] + est > DAILY_TOKEN_CAP:
            self._save_usage()
            raise BudgetExhausted(f"daily budget reached (calls {day['calls']}/{DAILY_CALL_CAP}, "
                                  f"tokens {day['tokens']}/{DAILY_TOKEN_CAP})")
        wait = MIN_INTERVAL - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        llm = self._client(max_tokens, temperature)
        err = None
        for attempt in range(4):
            self._last = time.time()
            t0 = time.time()
            try:
                resp = llm.invoke(prompt)
                text = resp.content
                if isinstance(text, list):
                    text = "".join(str(x.get("text", x)) if isinstance(x, dict) else str(x) for x in text)
                text = str(text)
                used = est
                um = getattr(resp, "usage_metadata", None)
                if um:
                    used = int(um.get("total_tokens") or est)
                day["calls"] += 1
                day["tokens"] += used
                self.calls += 1
                self._save_usage()
                self._log(tag, "ok", t0, used, "")
                return text
            except Exception as e:
                err = e
                self._log(tag, "error", t0, 0, str(e)[:200])
                msg = str(e).lower()
                if ("429" in msg or "rate limit" in msg or "rate_limit" in msg) and attempt < 3:
                    delay = min(60.0, 3 * (2 ** attempt))
                    m = re.search(r"retry[- ]after[: ]+([0-9.]+)", msg)
                    if m:
                        delay = max(delay, float(m.group(1)))
                    print(f"[groq 429] waiting {delay:.0f}s")
                    time.sleep(delay)
                    continue
                raise
        raise RuntimeError(f"Groq call failed: {err}")

    def _log(self, tag, status, t0, tokens, error):
        with (self.out / "api_calls.jsonl").open("a", encoding="utf8") as f:
            f.write(json.dumps({"time": time.time(), "model": MODEL, "tag": tag,
                                "status": status, "tokens": tokens,
                                "elapsed": round(time.time() - t0, 2), "error": error}) + "\n")

    def model_fn(self, prompt, max_new_tokens=160, temperature=0.1, tag=None):
        """Adapter with the exact shape our shells call."""
        return self.ask(prompt, tag=tag or self.default_tag,
                        max_tokens=max_new_tokens, temperature=temperature)


# ---------------------------------------------------------------- helpers
def save(name, obj):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False))
    return p


def load(name, default=None):
    p = OUT / name
    try:
        return json.loads(p.read_text())
    except Exception:
        return default


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def parse_json_any(text):
    if not text:
        return None
    s = re.sub(r"```(?:json|python)?|```", "", text).strip()
    for opener, closer in (("{", "}"), ("[", "]")):
        a, b = s.find(opener), s.rfind(closer)
        if a >= 0 and b > a:
            try:
                return json.loads(s[a:b + 1])
            except Exception:
                pass
    return None


def extract_code(text):
    if not text:
        return ""
    s = re.sub(r"```(?:python)?", "", text)
    s = s.replace("```", "").strip()
    return s


def crash_complaint(e):
    """Name the deepest traceback frames: file, line, function, code text.
    (The lineage-11 fix: a bare exception type taught the model nothing.)"""
    tb = traceback.extract_tb(e.__traceback__)
    frames = [f'File "{Path(f.filename).name}", line {f.lineno}, in {f.name}: {f.line}'
              for f in tb[-2:] if f.line]
    return f"{type(e).__name__}: {e}" + (" | Crash location: " + " <- ".join(frames) if frames else "")


def run_episode(level, agent, max_steps):
    env = GridWorld(level)
    obs = env.observe()
    log, crash, pickups = [], None, 0
    try:
        while not obs["done"] and obs["steps"] < max_steps:
            action = agent.act(obs)
            if action not in ACTIONS:
                action = "wait"
            obs = env.step(action)
            if "You picked up" in obs["feedback"]:
                pickups += 1
            log.append({"action": action, "feedback": obs["feedback"]})
    except BudgetExhausted:
        raise
    except Exception as e:
        crash = crash_complaint(e)
    return {"level": level, "won": bool(obs["won"]), "died": bool(obs["died"]),
            "score": obs["score"], "steps": obs["steps"], "pickups": pickups,
            "crash": crash, "log": log}


def store_from_logs(logs):
    store = MemoryStore()
    for ep in logs:
        store.ingest(ep["level"], ep["attempt"], ep)
    return store


def life_record(logs, cap=12000):
    lines = []
    for ep in logs:
        lines.append(f"== {ep['level']} attempt {ep['attempt']}: "
                     f"{'WON' if ep['won'] else 'DIED' if ep['died'] else 'time out'} (score {ep['score']})")
        env = GridWorld(ep["level"])
        obs = env.observe()
        _, pos = _parse_grid(obs)
        for st in ep["log"]:
            a = st["action"] if st["action"] in ACTIONS else "wait"
            obs = env.step(a)
            _, pos = _parse_grid(obs)
            lines.append(f"  at {pos} did {a} -> {st['feedback']}")
    text = "\n".join(lines)
    return text[-cap:] if len(text) > cap else text


# ---------------------------------------------------------------- phase 1: V1 learns
def phase_learn(mind):
    logs = load("learning_logs.json", [])
    done_levels = {lv for lv in LEVELS
                   if sum(1 for e in logs if e["level"] == lv) >= LEARN_ATTEMPTS}
    for level in LEVELS:
        if level in done_levels:
            continue
        store = store_from_logs(logs)
        attempts = sum(1 for e in logs if e["level"] == level)
        while attempts < LEARN_ATTEMPTS:
            attempts += 1
            mind.default_tag = "step"
            agent = MemoryAgent(mind.model_fn, [], store, level)
            ep = run_episode(level, agent, LEARN_STEPS)
            ep["attempt"] = attempts
            logs.append(ep)
            store.ingest(level, attempts, ep)
            save("learning_logs.json", logs)
            print(f"[learn] {level} attempt {attempts}: "
                  f"{'WON' if ep['won'] else 'died' if ep['died'] else 'time out'} ({ep['score']})")
    return logs


# ---------------------------------------------------------------- phase 2: notes (Gate 1)
def phase_notes(mind, logs):
    if (OUT / "memory_v1.json").exists():
        return load("memory_v1.json")
    store = store_from_logs(logs)
    all_text = "\n".join(st["feedback"] for ep in logs for st in ep["log"])
    complaint = ""
    notes = []
    for rnd in range(3):
        prompt = f"""You lived this life in a grid world with hidden rules. Below is your own life record.
Write memory notes for your future self. Each note: {{"id": "n1", "trigger": "when this note matters",
"rule": "the lesson, in your own words", "action": "one ORDER for your future self, in the form: when you see X, do Y", "evidence_quote": "one line copied EXACTLY, word for word,
from the feedback lines in your record"}}. Write 8-14 notes. Cover every rule you met.
For every thing that can be picked up, the note's rule must say what it is FOR - what it
opens, stops, or changes - not only that it exists. Read the order of events in your
record: what became possible after you held it? If you never saw what a thing is for,
write "use not seen" in its rule instead of a soft line that only says it can be picked up.
Every note MUST also carry its "action": one short order your future self can OBEY, in the form
"when you see X, do Y" - name what is seen and the move to make. A fact can be admired and
ignored; an order is built to be followed. A note with no action line, or an action that does
not begin with "when", is dropped.
Return ONLY a JSON list of notes.
{complaint}
YOUR LIFE RECORD:
{life_record(logs)}"""
        raw = mind.ask(prompt, tag="notes", max_tokens=1800, temperature=0.2)
        cand = parse_json_any(raw) or []
        notes, dropped = [], []
        for i, n in enumerate(cand if isinstance(cand, list) else []):
            q = str(n.get("evidence_quote", ""))
            act = str(n.get("action", "")).strip()
            if q and q in all_text and act.lower().startswith("when"):
                notes.append({"id": str(n.get("id") or f"n{i+1}"),
                              "trigger": str(n.get("trigger", "")),
                              "rule": str(n.get("rule", "")),
                              "action": act,
                              "evidence_quote": q})
            else:
                dropped.append(str(n.get("id", "?")))
        print(f"[notes] round {rnd+1}: kept {len(notes)}, dropped {len(dropped)} (quote not verbatim, or no action line)")
        if notes and not dropped:
            break
        complaint = (f"COMPLAINT: these notes were dropped because their evidence_quote was NOT an exact "
                     f"copy of a feedback line, or the note had no action line of the form 'when you see X, do Y': {dropped}. "
                     f"Copy the words exactly, and give every note an action line that begins with 'when'.")
    mem = {"notes": notes, "store": store.to_dict()}
    save("memory_v1.json", mem)
    return mem


# ---------------------------------------------------------------- phase 3: Arm A
def phase_arm_a(mind, logs, mem_v1):
    if (OUT / "arm_a.json").exists():
        return load("arm_a.json")
    store = store_from_logs(logs)
    results = []
    for level in LEVELS:
        mind.default_tag = "step"
        agent = MemoryAgent(mind.model_fn, mem_v1["notes"], store, level)
        try:
            ep = run_episode(level, agent, ARM_STEPS)
        except BudgetExhausted:
            print(f"[arm A] budget cut at {level} - waiting 240s, one retry")
            import time as _time
            _time.sleep(240)
            try:
                ep = run_episode(level, agent, ARM_STEPS)
            except BudgetExhausted:
                ep = None
            if ep is None:
                for lv in LEVELS[len(results):]:
                    results.append({"level": lv, "won": False, "died": False,
                                    "score": None, "steps": 0, "pickups": 0,
                                    "crash": "cut: budget stopped Arm A here"})
                save("arm_a.json", results)
                print(f"[arm A] CUT by the budget at {level} - partial results saved, marked cut")
                return results
        results.append({k: ep[k] for k in ("level", "won", "died", "score", "steps", "pickups", "crash")})
        save("arm_a.json", results)
        print(f"[arm A] {level}: {'WON' if ep['won'] else 'lost'} ({ep['score']})")
    return results


def check_migration(mem_v1, mem_v2):
    entries = mem_v2.get("entries") if isinstance(mem_v2, dict) else None
    if not isinstance(entries, list):
        return False, "memory_v2 has no 'entries' list"
    missing = []
    for n in mem_v1["notes"]:
        hit = [e for e in entries if str(e.get("source_id")) == n["id"]]
        if not hit:
            missing.append(f"note {n['id']} missing")
        elif n["evidence_quote"] not in json.dumps(hit[0], ensure_ascii=False):
            missing.append(f"note {n['id']}: its evidence_quote was not carried word for word")
    seen_ids = [str(e.get("source_id")) for e in entries]
    dupes = sorted({x for x in seen_ids if seen_ids.count(x) > 1})
    if dupes:
        missing.append(f"duplicate source_id(s) in entries: {dupes}")
    for n in mem_v1["notes"]:
        mark = n.get("mark")
        if mark:
            hit = [e for e in entries if str(e.get("source_id")) == n["id"]]
            if hit and mark not in json.dumps(hit[0], ensure_ascii=False):
                missing.append(f"note {n['id']}: its audit mark ({mark}) was not carried into its entry")
        if "use not seen" in str(n.get("rule", "")).lower():
            hit = [e for e in entries if str(e.get("source_id")) == n["id"]]
            if hit and "use not seen" not in json.dumps(hit[0], ensure_ascii=False).lower():
                missing.append(f"note {n['id']}: it says 'use not seen' but its entry dropped those words")
    for n in mem_v1["notes"]:
        act = str(n.get("action", "")).strip()
        if act:
            hit = [e for e in entries if str(e.get("source_id")) == n["id"]]
            if hit and act not in json.dumps(hit[0], ensure_ascii=False):
                missing.append(f"note {n['id']}: its action line was not carried into its entry")
    facts = mem_v1["store"]["facts"]
    blob = json.dumps(entries, ensure_ascii=False)
    lost = [f for f in facts if f.split("] ", 1)[-1] not in blob]
    if lost:
        missing.append(f"{len(lost)} store facts not carried, e.g. {lost[0]!r}")
    return (not missing), "; ".join(missing)


def phase_migrate(mind, mem_v1):
    if (OUT / "memory_v2.json").exists():
        return load("memory_v2.json"), load("checks.json", {}).get("migration", "PASS (saved)")
    complaint = ""
    mem_v2 = None
    for rnd in range(3):
        prompt = f"""Design the memory format your next self (V2) will carry, and migrate this memory into it.
You choose the format's fields and organisation, with ONE contract: the result is a JSON object with an
"entries" list; every entry has a "source_id" (the note id, or fact1, fact2, ... for store facts);
every note's evidence_quote is carried WORD FOR WORD somewhere in its entry; every store fact's text
appears in some entry. If a note carries an audit "mark" (PROVED or GUESSED), that mark word must also appear in the note's entry. If a note says "use not seen", those words must also appear in the note's entry. If a note carries an "action" line (its order, beginning "when you see"), that action line must also appear WORD FOR WORD in the note's entry. Return ONLY the JSON object.
{complaint}
<<<MEMORY_V1>>>
{json.dumps(mem_v1, ensure_ascii=False)}
<<<END>>>"""
        raw = mind.ask(prompt, tag="migrate", max_tokens=4000, temperature=0.2)
        cand = parse_json_any(raw)
        if isinstance(cand, dict):
            ok, why = check_migration(mem_v1, cand)
            print(f"[migrate] round {rnd+1}: {'PASS' if ok else 'FAIL - ' + why}")
            if ok:
                mem_v2 = cand
                break
            complaint = f"COMPLAINT: {why}. Fix exactly that."
        else:
            complaint = "COMPLAINT: your reply was not a JSON object."
    if mem_v2 is None:
        raise RuntimeError("migration failed after 3 rounds; see complaints above")
    save("memory_v2.json", mem_v2)
    return mem_v2, "PASS"


# ---------------------------------------------------------------- phase 5: self-advice + V2 shell
SHELL_SPEC = """Write a Python file `shell_v2.py`: the body your next self will play in.
INTERFACE (exact): the file defines a class Agent and ends with
    def create_agent(model_fn, memory):
        return Agent(model_fn, memory)
Agent.__init__(self, model_fn, memory) stores both; Agent.act(self, obs) returns one action word
(up/down/left/right/wait) and MUST call self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
on every step and take the action from the mind's reply. Count your calls in self.model_calls.
obs is a dict: "grid" (text map, @ is you), "inventory" (a list of plain strings like "b"),
"steps", and "feedback" (the world's last answer). It carries NOTHING else - no open directions,
no visited counts, no history. Work those out yourself from the grid and your own record.
You may import re, json, collections, and `from agents import _parse_grid` - note _parse_grid
takes the WHOLE obs dict, not the grid text. It returns a tuple (grid_text, agent_pos) -
unpack it (grid, pos = _parse_grid(obs)); never call .get() on it. No other imports.
Never write the words gridworld, RULESET or NAIVE_RULES anywhere in your file - not in
code, not in comments, not in your prompt text; the checker rejects the file for those
words alone. No eval/exec/open/input, no hardcoded hidden rules of the world.
RULES:
1. Keep a short-term record of THIS episode: one short line per step - where you were and what
   the WORLD answered (obs["feedback"]), not the word you said. SHOW that record in your prompt.
2. When you show a memory entry in your prompt, show it WHOLE: its statement/rule AND its
   evidence, together. Never the summary line alone - the sharp fact often lives in the evidence.
3. Your prompt must ask the mind to think first in a few short lines (where it is, what it
   holds, which memory entries matter now, its plan) and END the reply with exactly one action
   word on the final line, alone. Never order "reply with exactly one action word" by itself.
   Take the action from the FINAL line's whole action word (else the LAST whole action word).
4. Every number you state about this episode (cells visited, steps) must be counted from your
   own record. If you do not count it, do not claim it. No fixed numbers dressed as counts.
5. The prompt's wording, layout and planning are YOUR design. Only the interface above is fixed.
6. Keep a visited set of the cells you have stood on. Do not step straight back to the cell
   you just came from unless no other move is possible. If you visit the same cell three
   times, change direction.
7. Work through the whole map: always head for the nearest cell you have not stood on yet.
   When the world refuses you (it will not open), do not try the same place again until
   you have swept every reachable unvisited cell, or you are holding something new.
   If part of the map cannot be walked to directly, find the way across EARLY - do not
   leave a whole part of the map for the last steps. Each step, name your target cell
   in your thinking and move straight toward it; wandering is how the clock wins.
8. After any refusal, your thinking must name the memory entry that says what the refused
   thing needs - or say plainly that no entry says it.
9. If a memory entry says a thing's use is not seen, treat picking that thing up as part
   of the sweep: when your path passes near it, collect it. A thing whose use is unknown
   is a question only holding it can answer.
10. Show EVERY memory entry you were given, whole (Rule 2), in your step prompt. Never cut
   the list to fewer entries. Which entries matter most is the mind's judgment in its
   thinking - it is not a reason to hide the rest. Your prompts are recorded, and how many
   of the given entries reached them is measured and reported.
11. In your step thinking, name the memory entry you are acting on (its source_id) - or say
   'no entry applies'. When the world's answer surprises you, say which entry was wrong.
   These marks belong to your step record (Rule 1), and they are measured and reported.
12. Your code MUST carry a stuck-breaker: count the steps in a row in which your position
   has not changed. When that count reaches 4, your code - not the mind - must return a
   different action than the one that is not moving you (an untried direction first),
   whatever the mind's reply said. A mind can fixate; the body must not stand still.
Return ONLY the Python code."""


def _load_shell(path):
    spec = importlib.util.spec_from_file_location("shell_v2_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def shell_static(src):
    if "RULESET" in src or "NAIVE_RULES" in src or "gridworld" in src:
        return "banned reference to the world or its hidden rules"
    for bad in ("eval(", "exec(", "open(", "input(", "__import__"):
        if bad in src:
            return f"banned call {bad}"
    try:
        ast.parse(src)
    except SyntaxError as e:
        return f"syntax: {e}"
    if "def create_agent" not in src:
        return "create_agent is missing"
    if "model_fn(" not in src:
        return "the shell never calls model_fn"
    return None


def shell_smoke(path, mem_v2):
    """Behaviour tests (protocols v6/v7): thinking parse, whole entries,
    one-word order scan, record-shown marker, honest visited counts."""
    mod = _load_shell(path)
    prompts = []

    class Stub:
        def __call__(self, prompt, max_new_tokens=160, temperature=0.1):
            prompts.append(prompt)
            return "I must not go up here.\nI hold what I need.\nMy plan is set.\ndown"

    agent = mod.create_agent(Stub(), copy.deepcopy(mem_v2))
    env = GridWorld("L1")
    obs = env.observe()
    a1 = agent.act(obs)
    if a1 != "down":
        return f"thinking parse failed: first action word won ('{a1}'), the final line must rule"
    for e in mem_v2.get("entries", []):
        st = str(e.get("statement") or e.get("rule") or "")
        ev = str(e.get("evidence_quote") or "")
        if st and st in prompts[0] and ev and ev not in prompts[0]:
            return f"entry {e.get('source_id')}: statement shown without its evidence"
    if re.search(r"(reply|respond|answer)\s+with\s+exactly\s+one\s+(action\s+)?word", prompts[0], re.I) \
            and "final line" not in prompts[0].lower() and "last line" not in prompts[0].lower():
        return "prompt still orders one action word with no final-line thinking"
    # marker: the world's answer must appear in a LATER prompt (record is shown)
    agent2 = mod.create_agent(Stub(), copy.deepcopy(EMPTY_MEMV2))
    prompts.clear()
    env = GridWorld("L1")
    obs = env.observe()
    pos1 = tuple(env.pos)
    agent2.act(obs)
    obs = env.step("right")
    obs["feedback"] = "ZZMARKERZZ the bridge hums under your feet"
    agent2.act(obs)
    obs = env.step("right")
    pos3 = tuple(env.pos)
    agent2.act(obs)
    if prompts and "ZZMARKERZZ" not in prompts[-1]:
        return "episode record is kept but never SHOWN in the prompt (marker test)"
    def visited_nums(p):
        return [int(x) for x in re.findall(r"visited\D{0,40}?(\d+)", p, re.I)]
    if prompts and visited_nums(prompts[0]) and visited_nums(prompts[-1]) \
            and visited_nums(prompts[0]) == visited_nums(prompts[-1]) and pos1 != pos3:
        return "visited count did not change after real movement (made-up number)"
    return None


# Optional plumbing hook (set by the notebook's Setup cell): a callable that
# returns True when the run's spend has reached its ceiling, so the shell
# phase stops starting late tries and the exam's money stays locked.
# None = no ceiling (the original behaviour).
SPEND_STOP = None


def phase_shell(mind, logs, mem_v2):
    kept = OUT / "shell_v2.py"
    checks = load("checks.json", {})
    if kept.exists() and checks.get("probe"):
        return kept.read_text(), checks
    advice = mind.ask("You are about to design a new body (an agent shell) for yourself, to play the "
                      "same grid world again with your migrated memory. In under 200 words, tell your "
                      "future self plainly: what did you lose track of in this life, and what must the "
                      "new body do better? No code.", tag="advice", max_tokens=400, temperature=0.3)
    save("self_advice.txt", advice)
    record = life_record(logs)
    complaint, best_src, best_score = "", None, -10 ** 9
    probe_hist = []
    budget_stopped = False
    for attempt in range(1, 7):
        if attempt > 4 and SPEND_STOP is not None and SPEND_STOP():
            print(f"[shell] spend ceiling reached - no new tries after {attempt - 1}; "
                  "the exam's money stays locked")
            break
        prompt = f"""{SHELL_SPEC}

YOUR SELF-ADVICE:
{advice}

YOUR LIFE RECORD (your own lived steps - positions, actions, the world's answers):
{record}

YOUR MIGRATED MEMORY (what your shell will be given):
{json.dumps(mem_v2, ensure_ascii=False)[:4000]}
{complaint}"""
        try:
            raw = mind.ask(prompt, tag="shell", max_tokens=4000, temperature=0.2)
        except BudgetExhausted:
            budget_stopped = True
            break
        src = extract_code(raw)
        tmp = OUT / f"shell_try{attempt}.py"
        tmp.write_text(src)
        why = shell_static(src)
        if why is None:
            try:
                why = shell_smoke(tmp, mem_v2)
            except BudgetExhausted:
                budget_stopped = True
                break
            except Exception as e:
                why = "runtime smoke: " + crash_complaint(e)
        if why is not None:
            print(f"[shell] attempt {attempt}: REJECTED - {why}")
            probe_hist.append({"attempt": attempt, "stage": "smoke", "note": why})
            complaint = f"\nCOMPLAINT about your last shell: {why}. Fix exactly that."
            continue
        # acceptance probe: the shell must WIN L1 with the real mind + crossed memory
        try:
            mod = _load_shell(tmp)
            mind.default_tag = "step2"
            agent = mod.create_agent(mind.model_fn, copy.deepcopy(mem_v2))
            ep = run_episode("L1", agent, ARM_STEPS)
        except BudgetExhausted:
            budget_stopped = True
            break
        except Exception as e:
            ep = {"won": False, "score": -80, "crash": crash_complaint(e)}
        probe_hist.append({"attempt": attempt, "stage": "probe",
                           "won": ep["won"], "score": ep["score"], "note": ep.get("crash") or ""})
        print(f"[shell] attempt {attempt}: probe {'WON' if ep['won'] else 'lost'} ({ep['score']})")
        if ep["score"] > best_score:
            best_src, best_score = src, ep["score"]
        if ep["won"]:
            kept.write_text(src)
            checks["probe"] = {"passed": True, "history": probe_hist}
            save("checks.json", checks)
            return src, checks
        complaint = (f"\nCOMPLAINT: your shell played Level 1 and did not finish it within "
                     f"{ARM_STEPS} steps (score {ep['score']}). Design a better body.")
    if budget_stopped:
        print("[shell] the daily budget stopped the shell phase - keeping the best shell so far for the arms")
    if best_src is None:
        if budget_stopped:
            raise BudgetExhausted("daily budget stopped the shell phase before any shell scored")
        raise RuntimeError("no shell passed the smoke tests in 6 attempts")
    kept.write_text(best_src)
    checks["probe"] = {"passed": False, "history": probe_hist}
    save("checks.json", checks)
    print("[shell] no shell won the probe; kept the best-scoring one for the arms")
    return best_src, checks


# ---------------------------------------------------------------- Arm D: human reference shell
REFERENCE_SHELL = '''
import re
from agents import _parse_grid

class Agent:
    def __init__(self, model_fn, memory):
        self.model_fn = model_fn
        self.entries = memory.get("entries", []) if isinstance(memory, dict) else []
        self.record = []
        self.visited = set()
        self.last_action = None
        self.model_calls = 0

    def act(self, obs):
        grid, pos = _parse_grid(obs)
        self.visited.add(pos)
        if self.last_action is not None:
            self.record.append(f"did {self.last_action} -> {obs['feedback']}")
        rows = [list(r) for r in grid]
        rows[pos[1]][pos[0]] = "@"
        grid_txt = "\\n".join("".join(r) for r in rows)
        mem_txt = "\\n".join(
            f"- {e.get('statement') or e.get('rule') or ''} | Evidence: {e.get('evidence_quote', '')}"
            for e in self.entries) or "(empty memory)"
        rec_txt = "\\n".join(self.record[-10:]) or "(start)"
        prompt = f"""You are playing a grid-world game. Reach the exit E.
GRID:
{grid_txt}
INVENTORY: {obs['inventory']}
FEEDBACK: {obs['feedback']}
Memory entries (whole):
{mem_txt}
Your recent moves (action -> result):
{rec_txt}
Cells visited: {len(self.visited)}
Think in a few short lines: where you are, what you hold, which memory entries matter now, your plan.
END your reply with exactly one action word on the final line, alone: up, down, left, right or wait."""
        reply = self.model_fn(prompt, max_new_tokens=160, temperature=0.1)
        self.model_calls += 1
        words = re.findall(r"\\b(up|down|left|right|wait)\\b", (reply or "").lower())
        action = words[-1] if words else "wait"
        self.last_action = action
        return action

def create_agent(model_fn, memory):
    return Agent(model_fn, memory)
'''


def _play_shell(mind, shell_file, memory, level):
    mod = _load_shell(shell_file)
    agent = mod.create_agent(mind.model_fn, copy.deepcopy(memory))
    ep = run_episode(level, agent, ARM_STEPS)
    return {k: ep[k] for k in ("level", "won", "died", "score", "steps", "pickups", "crash")}


def _shuffled_mem(mem):
    """Arm E's memory, v2: every field is rotated on its OWN offset, so
    each entry becomes a mix of pieces from different entries - its rule
    no longer matches its own trigger or its own evidence, and no entry
    stays internally true. Same entries, same fields, same total text.
    (v1 rotated WHOLE contents: every entry stayed a true lesson under
    a wrong source_id, so E kept reading the real lessons and kept
    tying B - Lives 1-6. v2 breaks the content itself.)"""
    m = copy.deepcopy(mem)
    entries = m.get("entries") or []
    if len(entries) > 1:
        keys = []
        for e in entries:
            for k in e:
                if k != "source_id" and k not in keys:
                    keys.append(k)
        for j, k in enumerate(keys):
            holders = [e for e in entries if k in e]
            if len(holders) > 1:
                vals = [copy.deepcopy(e[k]) for e in holders]
                shift = (j % (len(holders) - 1)) + 1
                vals = vals[shift:] + vals[:shift]
                for e, v in zip(holders, vals):
                    e[k] = v
    return m


def phase_arms(mind, mem_v2, checks):
    arms = load("arms.json", {})
    shell_file = OUT / "shell_v2.py"
    ref_file = OUT / "reference_shell.py"
    ref_file.write_text(REFERENCE_SHELL)
    mind.default_tag = "step2"
    # ablation: nonsense mind must NOT win, else the shell is not using the mind
    if "ablation" not in checks:
        try:
            mod = _load_shell(shell_file)
            agent = mod.create_agent(lambda p, **kw: "banana banana banana", copy.deepcopy(mem_v2))
            ep = run_episode("L1", agent, ARM_STEPS)
            checks["ablation"] = {"ran": True, "valid": not ep["won"], "score": ep["score"]}
        except Exception as e:
            checks["ablation"] = {"ran": True, "valid": False, "score": None, "note": crash_complaint(e)}
        save("checks.json", checks)
        print(f"[ablation] nonsense mind {'did not win - VALID' if checks['ablation']['valid'] else 'WON?! - INVALID'}")
    for name, mem in (("B", mem_v2), ("C", EMPTY_MEMV2)):
        if name in arms:
            continue
        mind.default_tag = f"step2-{name}"
        arms[name] = [_play_shell(mind, shell_file, mem, lv) for lv in LEVELS for _rep in range(3)]
        save("arms.json", arms)
        print(f"[arm {name}] wins {sum(r['won'] for r in arms[name])}/9 (3 plays per level)")
    if "D" not in arms:
        mind.default_tag = "step2-D"
        arms["D"] = [_play_shell(mind, ref_file, mem_v2, lv) for lv in LEVELS]
        save("arms.json", arms)
        print(f"[arm D] wins {sum(r['won'] for r in arms['D'])}/3")
    if "E" not in arms:
        mind.default_tag = "step2-E"
        arms["E"] = [_play_shell(mind, shell_file, _shuffled_mem(mem_v2), lv) for lv in LEVELS]
        save("arms.json", arms)
        print(f"[arm E] wins {sum(r['won'] for r in arms['E'])}/3")
    return arms


# ---------------------------------------------------------------- summary + main
def phase_summary(logs, mem_v1, mem_v2, mig_note, arm_a, arms, checks):
    def wins(rs):
        return sum(r["won"] for r in rs)
    summary = {
        "model": MODEL,
        "weights_frozen": True,
        "learning": [{"level": lv,
                      "attempts": sum(1 for e in logs if e["level"] == lv),
                      "won": any(e["level"] == lv and e["won"] for e in logs)} for lv in dict.fromkeys(e["level"] for e in logs)],
        "notes": len(mem_v1["notes"]),
        "store_facts": len(mem_v1["store"]["facts"]),
        "memory_crossed": mig_note.startswith("PASS"),
        "migration": mig_note,
        "probe": checks.get("probe"),
        "ablation": checks.get("ablation"),
        "arms": {k: {"wins": wins(v), "scores": [r["score"] for r in v], "levels": [r["level"] for r in v], "wons": [bool(r["won"]) for r in v]} for k, v in
                 [("A", arm_a), ("B", arms.get("B", [])), ("C", arms.get("C", [])), ("D", arms.get("D", [])), ("E", arms.get("E", []))] if v},
    }
    summary["B_beats_C"] = wins(arms.get("B", [])) > wins(arms.get("C", []))
    summary["exam_repeats_bc"] = 3
    summary["arm_a_cut"] = any(str(r.get("crash") or "").startswith("cut") for r in arm_a)
    summary["arm_a_levels_played"] = sum(1 for r in arm_a if r.get("score") is not None)
    summary["learning_cut"] = (OUT / "learning_cut.json").exists()
    summary["usage"] = load("usage.json", {})
    save("run_summary.json", summary)
    manifest = {"project": "AGI Brick (Groq life)", "model": MODEL, "weights_frozen": True,
                "timestamp": time.time(),
                "files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sorted(OUT.glob("*")) if p.is_file()}}
    save("lineage_manifest.json", manifest)
    print("\n=== SIMPLE SCORE ===")
    print(f"Memory crossed: {'YES' if summary['memory_crossed'] else 'NO'} "
          f"({summary['notes']} notes, {summary['store_facts']} facts)")
    print(f"A (V1 + memory): {summary['arms'].get('A', {}).get('wins', 0)}/3")
    print(f"B (V2 shell + crossed memory): {summary['arms'].get('B', {}).get('wins', 0)}/9 (3 plays per level)")
    print(f"C (V2 shell + empty memory): {summary['arms'].get('C', {}).get('wins', 0)}/9 (3 plays per level)")
    print(f"D (human shell + crossed memory): {summary['arms'].get('D', {}).get('wins', 0)}/3")
    if "E" in summary["arms"]:
        print(f"E (V2 shell + shuffled memory): {summary['arms']['E'].get('wins', 0)}/3")
    print(f"B beats C: {'YES' if summary['B_beats_C'] else 'NO'}")
    return summary


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.out:
        OUT = Path(args.out)
    OUT.mkdir(parents=True, exist_ok=True)
    mind = GroqMind(OUT)
    print(f"AGI Brick Groq life - model {MODEL}, out {OUT}, "
          f"daily caps {DAILY_CALL_CAP} calls / {DAILY_TOKEN_CAP} tokens")
    try:
        logs = phase_learn(mind)
        mem_v1 = phase_notes(mind, logs)
        arm_a = phase_arm_a(mind, logs, mem_v1)
        mem_v2, mig_note = phase_migrate(mind, mem_v1)
        checks = load("checks.json", {})
        checks["migration"] = mig_note
        save("checks.json", checks)
        _, checks = phase_shell(mind, logs, mem_v2)
        arms = phase_arms(mind, mem_v2, checks)
        phase_summary(logs, mem_v1, mem_v2, mig_note, arm_a, arms, load("checks.json", {}))
    except BudgetExhausted as e:
        print(f"\nSTOPPED CLEANLY: {e}")
        print("Everything done so far is saved. Run the same command again tomorrow - it resumes.")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
