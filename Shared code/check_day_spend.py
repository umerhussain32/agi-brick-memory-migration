#!/usr/bin/env python3
"""Pre-launch budget check (Life 7 lesson): how many Gemini calls has
this Pacific day ALREADY used, across every run folder?

The pool's own usage file is per-run and starts fresh each life, but
Google's caps are per project per day and span all lives. Read THIS
number before launching: one full life per Pacific day, and state the
combined figure. Usage: python3 check_day_spend.py [YYYY-MM-DD]
(default: today's Pacific date)."""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

day = sys.argv[1] if len(sys.argv) > 1 else datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
base = Path(__file__).parent / "kaggle_runs"
total = 0
for f in sorted(base.glob("*/gemini_life_data/usage_pool.json")):
    u = json.loads(f.read_text())
    calls = sum(d["calls"] for d in u.get(day, {}).values())
    if calls:
        print(f"{calls:6d}  {f.parent.parent.name}")
        total += calls
print(f"TOTAL for Pacific day {day}: {total} calls")
print("One full life uses ~1,300-1,900. Two full lives in one day starved Life 7")
print("(1,025 rate-limit hits; L5 never learned; Arm A cut at 0). Launch at most")
print("ONE full life per Pacific day (reset 1:00 PM PKT) unless Umer orders otherwise.")
