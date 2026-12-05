"""Run one full AGI Brick life on the Gemini Flash-Lite free tier.

The same life as every other run - agi_brick_groq.py phases, unchanged -
with a different mind: gemini-3.5-flash-lite behind 1-2 AI Studio project
keys (GeminiPool). The free tier allows 500 calls/day/project, resetting
1:00 PM PKT, so the life runs in daily slices: when the day's calls are
spent it stops cleanly, and running this same command again after the
reset continues exactly where it stopped.

Setup:  cp gemini_keys.json.example gemini_keys.json   (fill in real keys)
Run:    python run_gemini_life.py [--out gemini_life_data]
"""
import os, sys
from pathlib import Path

os.environ.setdefault("AGI_BRICK_MIN_INTERVAL", "5")
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import agi_brick_groq as ab
from gemini_pool import GeminiPool, GEMINI_MODEL


def main():
    out = "gemini_life_data"
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    pool = GeminiPool(Path(out))
    print(f"AGI Brick Gemini life - mind: {GEMINI_MODEL} (AI Studio free tier)")
    print("Doors loaded (labels only):", ", ".join(d[0] for d in pool.doors))
    for row in pool.pool_status():
        print(" ", row)
    ab.GroqMind = lambda o: pool
    sys.argv = ["agi_brick_groq.py", "--out", out]
    return ab.main()


if __name__ == "__main__":
    raise SystemExit(main())
