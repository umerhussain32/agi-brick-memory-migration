"""Round-robin check: calls must spread across all doors in turn."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gemini_pool import GeminiPool

seen = []

def fake_transport(label, provider, secret, prompt, max_tokens, temperature, tag):
    seen.append(label)
    return "ok", 10, 5

doors = [(f"gemini-{i}", "gemini", {"api_key": "fake"}) for i in range(1, 7)]
pool = GeminiPool(Path(tempfile.mkdtemp()), transport=fake_transport, doors=doors)
for _ in range(12):
    pool.ask("hello", tag="step", max_tokens=32)
expect = [f"gemini-{i}" for i in range(1, 7)] * 2
assert seen == expect, seen
counts = {d: pool._door_usage(d)["calls"] for d, _, _ in doors}
assert all(v == 2 for v in counts.values()), counts
print("ROTATION TEST PASSED - 12 calls spread evenly: gemini-1..6, gemini-1..6")
