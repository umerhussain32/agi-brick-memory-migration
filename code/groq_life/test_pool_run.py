"""Plumbing proof for the API key pool - NOT a real result.

Test A (rotation): a fake transport that reports enormous usage must burn
door after door in order (groq-1..groq-7, then cloudflare) and then raise
BudgetExhausted - never a crash, never a key leak into the logs.
Test B (full life): the whole AGI Brick life runs through PoolMind with an
oracle transport (the FakeMind from test_stub_run.py) and produces the same
artifacts as the single-key run.

Run: python test_pool_run.py
"""
import json, os, sys, tempfile
from pathlib import Path

os.environ["AGI_BRICK_MIN_INTERVAL"] = "0"
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import agi_brick_groq as ab
from mind_pool import PoolMind
from test_stub_run import FakeMind

FAKE_DOORS = [(f"groq-{i}", "groq", {"api_key": f"fake-{i}"}) for i in range(1, 8)] + \
             [("cloudflare", "cloudflare", {"account_id": "fake-acct", "api_token": "fake-tok"})]


def test_rotation():
    seen = []

    def huge_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
        seen.append(label)
        return "ok", 10 ** 9, 10 ** 9  # one call spends any door's whole day

    out = Path(tempfile.mkdtemp(prefix="pool_rotate_"))
    pool = PoolMind(out, transport=huge_transport, doors=FAKE_DOORS)
    for _ in range(8):
        pool.ask("hello", tag="step", max_tokens=8)
    try:
        pool.ask("hello", tag="step", max_tokens=8)
        raise AssertionError("9th call should have raised BudgetExhausted")
    except ab.BudgetExhausted:
        pass
    assert seen == [f"groq-{i}" for i in range(1, 8)] + ["cloudflare"], seen
    log = (out / "api_calls.jsonl").read_text()
    assert "fake-" not in log and "fake-tok" not in log, "a key value leaked into the log!"
    usage = json.loads((out / "usage_pool.json").read_text())
    today = list(usage.values())[0]
    assert today["groq-1"]["tokens"] >= 190000 and today["cloudflare"]["neurons"] >= 9500
    print("TEST A PASSED - doors rotated in order, then a clean BudgetExhausted stop")


def test_full_life():
    fake = FakeMind(Path(tempfile.mkdtemp()))

    def oracle_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
        if tag in ("step", "step2"):
            text = fake.model_fn(prompt, max_new_tokens=max_tokens,
                                 temperature=temperature, tag=tag)
        else:
            text = fake.ask(prompt, tag=tag, max_tokens=max_tokens, temperature=temperature)
        return text, len(prompt) // 4, max(1, len(text) // 4)

    out = Path(tempfile.mkdtemp(prefix="pool_life_"))
    pool = PoolMind(out, transport=oracle_transport, doors=FAKE_DOORS)
    ab.GroqMind = lambda o: pool
    sys.argv = ["agi_brick_groq.py", "--out", str(out)]
    rc = ab.main()
    assert rc == 0
    summary = json.loads((out / "run_summary.json").read_text())
    assert summary["memory_crossed"] is True
    assert summary["arms"]["A"]["wins"] == 3, "oracle V1 must win all (plumbing)"
    assert summary["arms"]["B"]["wins"] == 3, "oracle-driven V2 shell must win all (plumbing)"
    assert summary["ablation"]["valid"] is True
    usage = json.loads((out / "usage_pool.json").read_text())
    today = list(usage.values())[0]
    assert today["groq-1"]["calls"] > 0
    print("TEST B PASSED - full life ran through the pool, artifacts written")
    print("NOTE: oracle transport = plumbing proof only, never a real result.")


if __name__ == "__main__":
    test_rotation()
    test_full_life()
    print("ALL POOL TESTS PASSED")
