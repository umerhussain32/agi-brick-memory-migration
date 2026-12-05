"""Evaluation harness: runs agents on levels, and crash-checks generated code.

Crash taxonomy for self-written code (V2 / converter):
  syntax       - the file does not parse
  import       - imports fail
  runtime      - an exception escapes while playing
  timeout      - the smoke episode does not finish in time
  invalid_action - the agent returns actions outside the allowed set
"""

import json
import subprocess
import sys
import traceback

from gridworld import ACTIONS, EVAL_LEVELS, GridWorld

MAX_STEPS = 120


def run_episode(level_id, agent, max_steps=MAX_STEPS):
    env = GridWorld(level_id)
    obs = env.observe()
    crash = None
    invalid = 0
    try:
        while not obs["done"] and obs["steps"] < max_steps:
            action = agent.act(obs)
            if action not in ACTIONS:
                invalid += 1
                action = "wait"
            obs = env.step(action)
    except Exception:
        crash = traceback.format_exc(limit=3)
    return {
        "level": level_id,
        "won": bool(obs["won"]),
        "died": bool(obs["died"]),
        "score": obs["score"],
        "steps": obs["steps"],
        "invalid_actions": invalid,
        "crash": crash,
    }


def evaluate(agent, levels=EVAL_LEVELS, max_steps=MAX_STEPS):
    results = [run_episode(lvl, agent, max_steps) for lvl in levels]
    wins = sum(r["won"] for r in results)
    return {
        "levels": results,
        "win_rate": wins / len(results) if results else 0.0,
        "mean_score": sum(r["score"] for r in results) / len(results) if results else 0.0,
        "crashes": sum(1 for r in results if r["crash"]),
    }


_RUNNER = r"""
import importlib.util, json, sys
sys.path.insert(0, {workdir!r})
from gridworld import GridWorld, ACTIONS
spec = importlib.util.spec_from_file_location("gen_agent", {path!r})
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
memory = json.loads({memory_json!r})
agent = mod.create_agent(memory)
env = GridWorld({level!r})
obs = env.observe()
invalid = 0
while not obs["done"] and obs["steps"] < 60:
    a = agent.act(obs)
    if a not in ACTIONS:
        invalid += 1
        a = "wait"
    obs = env.step(a)
print(json.dumps({{"ok": True, "won": obs["won"], "invalid": invalid}}))
"""


def check_generated_agent(path, memory, workdir=".", level="L1", timeout=180):
    """Smoke-test a generated agent file in a subprocess; classify failures."""
    # Integrity rule: generated code must work from the memory it is given.
    # Peeking at the environment's hidden ruleset invalidates the run.
    try:
        source = open(path).read()
    except OSError as e:
        return {"status": "runtime", "detail": str(e)}
    if "RULESET" in source or "NAIVE_RULES" in source:
        return {"status": "rule_violation", "detail": "generated code references the hidden ruleset"}
    code = _RUNNER.format(
        workdir=workdir, path=str(path), memory_json=json.dumps(memory), level=level
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "detail": f"no finish within {timeout}s"}
    if proc.returncode == 0:
        try:
            out = json.loads(proc.stdout.strip().splitlines()[-1])
        except Exception:
            return {"status": "runtime", "detail": "unparseable runner output"}
        if out.get("invalid", 0) > 0:
            return {"status": "invalid_action", "detail": f"{out['invalid']} invalid actions"}
        return {"status": "ok", "detail": out}
    err = proc.stderr.strip().splitlines()
    tail = err[-1] if err else "unknown error"
    if "SyntaxError" in proc.stderr or "IndentationError" in proc.stderr:
        kind = "syntax"
    elif "ImportError" in proc.stderr or "ModuleNotFoundError" in proc.stderr:
        kind = "import"
    else:
        kind = "runtime"
    return {"status": kind, "detail": tail}
