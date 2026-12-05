"""Run one full AGI Brick life on the API key pool (gpt-oss-120b).

Same life as agi_brick_groq.py - every phase is reused unchanged - but the
mind is PoolMind: the same model behind 7 Groq keys + 1 Cloudflare account,
rotating only when a door's daily free budget is spent, stopping cleanly
when all doors are spent, and resuming on rerun.

Setup:  cp keys.json.example keys.json   (fill in the real keys)
        pip install -r requirements.txt
Run:    python run_api_life.py [--out agi_brick_pool_data]
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import agi_brick_groq as ab
from mind_pool import PoolMind


def main():
    out = "agi_brick_pool_data"
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    pool = PoolMind(Path(out))
    print("AGI Brick API life - mind: gpt-oss-120b (Groq + Cloudflare doors)")
    print("Doors loaded (labels only):", ", ".join(d[0] for d in pool.doors))
    for row in pool.pool_status():
        print(" ", row)
    ab.GroqMind = lambda o: pool
    sys.argv = ["agi_brick_groq.py", "--out", out]
    return ab.main()


if __name__ == "__main__":
    raise SystemExit(main())
