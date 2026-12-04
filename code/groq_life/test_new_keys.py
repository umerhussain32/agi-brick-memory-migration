"""Test Groq keys read from stdin (one per line), merge the valid new ones
into keys.json next to this script, and print ONLY labels and counts.
Key values are never printed or logged."""
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

HERE = Path(__file__).parent
KEYS_FILE = HERE / "keys.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def test_key(key):
    body = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [{"role": "user", "content": "Say OK"}],
        "max_tokens": 10,
    }).encode()
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json",
                 "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f"ERR {type(e).__name__}"


def main():
    existing = []
    if KEYS_FILE.exists():
        existing = json.loads(KEYS_FILE.read_text()).get("groq_keys", [])
    incoming = [ln.strip() for ln in sys.stdin.read().splitlines()
                if ln.strip().startswith("gsk_")]
    print(f"existing stored keys: {len(existing)}")
    print(f"keys received: {len(incoming)}")
    fresh = [k for k in incoming if k not in existing]
    dupes = len(incoming) - len(fresh)
    if dupes:
        print(f"already stored (skipped): {dupes}")
    alive = []
    for i, k in enumerate(fresh, 1):
        code = test_key(k)
        if code == 200:
            print(f"new key {i}: ALIVE")
            alive.append(k)
        elif code == 429:
            print(f"new key {i}: VALID but rate-limited right now (429) - kept")
            alive.append(k)
        else:
            print(f"new key {i}: REJECTED (HTTP {code}) - not stored")
    merged = existing + alive
    KEYS_FILE.write_text(json.dumps({"groq_keys": merged}, indent=1))
    os.chmod(KEYS_FILE, 0o600)
    print(f"stored now: {len(merged)} doors")
    print(f"daily budget at 190K tokens/door: ~{len(merged) * 190000:,} tokens")


if __name__ == "__main__":
    main()
