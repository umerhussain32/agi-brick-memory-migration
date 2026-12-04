"""Unit proof for the Life 4 transport fix (2026-11-29): a 429 whose
wording mentions the daily limit must REST the door briefly, not close
it for the day - and a truly spent day must still stop the run.

Run: python3 test_gemini_rest.py
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from gemini_pool import GeminiPool, GEMINI_CALL_CAP   # noqa: E402
from mind_pool import BudgetExhausted                  # noqa: E402

OUT = HERE / "_test_rest_out"
if OUT.exists():
    shutil.rmtree(OUT)

state = {"fails_left": 3}


def flaky_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
    if state["fails_left"] > 0:
        state["fails_left"] -= 1
        raise RuntimeError("429 daily rpd limit reached: requests per day quota")
    return ("the answer", 10, 5)


pool = GeminiPool(OUT, transport=flaky_transport,
                  doors=[("d1", "gemini", "k1"), ("d2", "gemini", "k2")])
pool.rest_seconds = 0.3
pool.max_rest_wait = 30

t0 = time.time()
reply = pool.ask("hello", tag="step")
assert reply == "the answer", reply
elapsed = time.time() - t0
usage = json.loads((OUT / "usage_pool.json").read_text())
day = next(iter(usage.values()))
for label, u in day.items():
    assert u["calls"] < GEMINI_CALL_CAP, f"{label} was closed for the day: {u}"
print(f"rest fix OK: ask survived 3 daily-wording 429s in {elapsed:.1f}s, "
      f"no door closed (calls: { {k: v['calls'] for k, v in day.items()} })")


def always_429(label, provider, secret, prompt, max_tokens, temperature, tag):
    raise RuntimeError("429 daily rpd limit reached: requests per day quota")


pool2 = GeminiPool(OUT / "two", transport=always_429,
                   doors=[("d1", "gemini", "k1")])
pool2.rest_seconds = 0.2
pool2.max_rest_wait = 1.0
try:
    pool2.ask("hello", tag="step")
    raise AssertionError("a permanently 429ing pool must raise BudgetExhausted")
except BudgetExhausted:
    print("bounded wait OK: permanent daily 429s still stop the run cleanly")

shutil.rmtree(OUT)
print("test_gemini_rest: ALL PASSED")
