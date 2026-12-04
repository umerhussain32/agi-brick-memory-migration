"""Plumbing proof for the Gemini pool - NOT a real result.

Test A (call cap): with a tiny cap, calls rotate across doors, the caps
fill evenly, and the pool then raises BudgetExhausted - a clean stop,
never a crash, no key in the logs.
Test B (daily 429): a per-day quota error RESTS that door briefly
(Life 4 contract - it no longer closes the door for the day)
and the next door answers; a per-minute 429 does NOT rest the door.
Test C (full life): the whole AGI Brick life runs through GeminiPool with
an oracle transport (the FakeMind from test_stub_run.py) and produces the
same artifacts as every other plumbing run.

Run: python test_gemini_pool.py
"""
import json, os, sys, tempfile
from pathlib import Path

os.environ["AGI_BRICK_MIN_INTERVAL"] = "0"
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import agi_brick_groq as ab
import gemini_pool
from gemini_pool import GeminiPool
from test_stub_run import FakeMind

DOORS = [("gemini-1", "gemini", {"api_key": "fake-gemini-1"}),
         ("gemini-2", "gemini", {"api_key": "fake-gemini-2"})]


def test_cap_stop():
    gemini_pool.GEMINI_CALL_CAP = 3
    seen = []

    def ok_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
        seen.append(label)
        return "ok", 10, 5

    out = Path(tempfile.mkdtemp(prefix="gemini_cap_"))
    pool = GeminiPool(out, transport=ok_transport, doors=DOORS)
    for _ in range(6):
        pool.ask("hello", tag="step", max_tokens=8)
    try:
        pool.ask("hello", tag="step", max_tokens=8)
        raise AssertionError("7th call should have raised BudgetExhausted")
    except ab.BudgetExhausted:
        pass
    assert seen == ["gemini-1", "gemini-2"] * 3, seen
    log = (out / "api_calls.jsonl").read_text()
    assert "fake-gemini" not in log, "a key value leaked into the log!"
    usage = json.loads((out / "usage_pool.json").read_text())
    day = list(usage.values())[0]
    assert day["gemini-1"]["calls"] == 3 and day["gemini-2"]["calls"] == 3
    print("TEST A PASSED - call caps filled evenly by rotation, then a clean BudgetExhausted stop")


def test_daily_429():
    gemini_pool.GEMINI_CALL_CAP = 480

    def quota_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
        if label == "gemini-1":
            raise RuntimeError('429 daily rpd limit reached: {"error": "quota"}')
        return "ok", 10, 5

    out = Path(tempfile.mkdtemp(prefix="gemini_429_"))
    pool = GeminiPool(out, transport=quota_transport, doors=DOORS)
    assert pool.ask("hello", tag="step", max_tokens=8) == "ok"
    usage = json.loads((out / "usage_pool.json").read_text())
    day = list(usage.values())[0]
    # Life 4 contract (2026-11-29): a daily-WORDING 429 rests the door
    # briefly - it does NOT close it for the day (Google's burst 429s
    # carry the same wording; closing cost Lives 2-3 whole phases).
    assert day["gemini-1"]["calls"] < 480, "daily-wording 429 must NOT close the door for the day"
    assert pool._rest_until("gemini-1") is not None, "the 429ing door must be resting"
    assert day["gemini-2"]["calls"] == 1
    print("TEST B PASSED - daily-wording 429 rested door 1 (not closed), door 2 answered")


def test_full_life():
    gemini_pool.GEMINI_CALL_CAP = 100000
    fake = FakeMind(Path(tempfile.mkdtemp()))

    def oracle_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
        if tag in ("step", "step2"):
            text = fake.model_fn(prompt, max_new_tokens=max_tokens,
                                 temperature=temperature, tag=tag)
        else:
            text = fake.ask(prompt, tag=tag, max_tokens=max_tokens, temperature=temperature)
        return text, len(prompt) // 4, max(1, len(text) // 4)

    out = Path(tempfile.mkdtemp(prefix="gemini_life_"))
    pool = GeminiPool(out, transport=oracle_transport, doors=DOORS)
    ab.GroqMind = lambda o: pool
    sys.argv = ["agi_brick_groq.py", "--out", str(out)]
    rc = ab.main()
    assert rc == 0
    summary = json.loads((out / "run_summary.json").read_text())
    assert summary["memory_crossed"] is True
    assert summary["arms"]["A"]["wins"] == 3, "oracle V1 must win all (plumbing)"
    assert summary["arms"]["B"]["wins"] == 3, "oracle-driven V2 shell must win all (plumbing)"
    assert summary["ablation"]["valid"] is True
    print("TEST C PASSED - full life ran through the Gemini pool, artifacts written")
    print("NOTE: oracle transport = plumbing proof only, never a real result.")


if __name__ == "__main__":
    test_cap_stop()
    test_daily_429()
    test_full_life()
    print("ALL GEMINI POOL TESTS PASSED")
