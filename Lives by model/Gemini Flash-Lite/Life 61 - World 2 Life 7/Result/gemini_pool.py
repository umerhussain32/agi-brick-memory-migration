"""GeminiPool - the AGI Brick life on Google's Gemini 3.5 Flash-Lite free tier.

A DIFFERENT mind from the Groq lives: gemini-3.5-flash-lite, served by
Google AI Studio's free tier. Transport is the official google-genai
SDK. Checked 2026-11-26 the hard way: raw HTTPS calls to the native
endpoint with the x-goog-api-key header were refused 403
PERMISSION_DENIED for EVERY key (five keys, two networks), while the
very same key answered at once through the SDK - from Umer's Colab and
from this machine. So the pool speaks through the SDK, never raw HTTP.
Everything else - the world, the phases, the gates, the shell spec - is
the exact same code as every other life (agi_brick_groq.py, unchanged).

Free-tier shape (checked 2026-11-25, two independent readings + Umer's
own AI Studio page): 500 requests per day PER PROJECT, no daily token
cap, 10-15 RPM, resets at midnight Pacific (= 1:00 PM PKT). So the
binding budget here is CALLS, counted per door per PACIFIC day. A life
needs ~650-1,050 calls, so one project runs it in 2-3 daily slices and
two projects in 1-2. When every door's calls are spent, the pool raises
BudgetExhausted: the life stops cleanly and the same command resumes it
after the next reset - the phases skip finished work by their files.

Keys file (gemini_keys.json next to this file, or $AGI_BRICK_GEMINI_KEYS_FILE):
    {"gemini_keys": ["AIza...", "..."]}
Env fallback: GEMINI_API_KEY (single key).
Key VALUES are never logged or written anywhere except that file itself.

Safety margin: cap is 480 of the reported 500 calls/day, the same kind
of margin the Groq pool keeps (950 of 1,000).
"""
import json, os, time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

os.environ.setdefault("AGI_BRICK_MIN_INTERVAL", "5")  # 12/min < free RPM

from agi_brick_groq import BudgetExhausted  # noqa: E402  (same class the phases catch)
from mind_pool import PoolMind  # noqa: E402

GEMINI_MODEL = os.getenv("AGI_BRICK_GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_CALL_CAP = int(os.getenv("AGI_BRICK_GEMINI_CALL_CAP", "480"))
PACIFIC = ZoneInfo("America/Los_Angeles")


def load_gemini_keys():
    path = Path(os.getenv("AGI_BRICK_GEMINI_KEYS_FILE",
                          Path(__file__).parent / "gemini_keys.json"))
    data = {}
    if path.exists():
        data = json.loads(path.read_text())
    keys = [k for k in data.get("gemini_keys", []) if k and not k.startswith("PUT-")]
    if not keys and os.getenv("GEMINI_API_KEY"):
        keys = [os.environ["GEMINI_API_KEY"]]
    return [(f"gemini-{i}", "gemini", {"api_key": k}) for i, k in enumerate(keys, 1)]


class GeminiPool(PoolMind):
    """PoolMind with Gemini doors: call-capped, Pacific-day accounting."""

    def __init__(self, out, transport=None, doors=None):
        super().__init__(out, transport=transport,
                         doors=doors if doors is not None else load_gemini_keys())
        self._clients = {}
        self._resting = {}        # label -> epoch when the door may be tried again
        self.rest_seconds = 90    # a daily-wording 429 rests a door this long

    # ------------------------------------------------------------ rotation
    def _door_order(self):
        # Round-robin: every call starts from the next door. The free tier
        # caps RPM per PROJECT (10-15), so draining one door at a time pins
        # the whole run to one project's low RPM and its 480/day cap.
        # Rotation spreads calls over all doors: the run's pace becomes the
        # model's own answer speed, each door rests between its calls (the
        # per-door 5s pacing in PoolMind.ask almost never binds), and the
        # daily caps fill evenly. If several keys share one project, the
        # daily-429 door closing still protects that project's cap.
        if not self.doors:
            return []
        start = self.calls % len(self.doors)
        return self.doors[start:] + self.doors[:start]

    # ------------------------------------------------------------ usage
    def _today(self):
        # the free tier resets at midnight Pacific, so the budget day is
        # the Pacific date, not UTC (the Groq pool's day) and not PKT.
        return datetime.now(PACIFIC).strftime("%Y-%m-%d")

    def pool_status(self):
        rows = []
        for label, provider, _ in self.doors:
            u = self._door_usage(label)
            rows.append(f"{label}: {u['calls']} calls (cap {GEMINI_CALL_CAP}/day), "
                        f"tokens {u['tokens']}")
        return rows

    # ------------------------------------------------------------ fit
    def _fits(self, label, provider, est_tokens, max_tokens):
        until = self._resting.get(label)
        if until is not None:
            if time.time() < until:
                return False
            del self._resting[label]
        return self._door_usage(label)["calls"] < GEMINI_CALL_CAP

    def _exhaust(self, label, provider):
        # A 429 whose wording mentions the daily limit is NOT proof the
        # day's quota is spent: Google's short-burst 429s carry the same
        # wording (World 2 Lives 2 and 3 lost whole phases to that trap -
        # the pool's own counts were only ~34 calls per door). Rest the
        # door briefly instead of closing it for the day. A truly spent
        # door simply earns another rest after each try while the other
        # doors carry on, and the recorded-call cap in _fits still stops
        # a door that really has used its day.
        self._resting[label] = time.time() + self.rest_seconds

    def _rest_until(self, label):
        until = self._resting.get(label)
        return until if until is not None and until > time.time() else None

    # ------------------------------------------------------------ transport
    def _real_transport(self, label, provider, secret, prompt, max_tokens, temperature, tag):
        # Official google-genai SDK - see the module docstring for why raw
        # HTTP is not used (403 for every key; SDK answers with the same key).
        from google import genai
        from google.genai import errors as genai_errors
        from google.genai import types as genai_types

        client = self._clients.get(label)
        if client is None:
            client = genai.Client(
                api_key=secret["api_key"],
                http_options=genai_types.HttpOptions(timeout=300_000))
            self._clients[label] = client
        resp = None
        last_server_error = None
        for _attempt in range(4):
            try:
                resp = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt,
                    config=genai_types.GenerateContentConfig(
                        max_output_tokens=max_tokens, temperature=temperature))
                break
            except genai_errors.ClientError as e:
                code = getattr(e, "code", None) or 400
                raw = str(e)[:400]
                if code == 429:
                    low = raw.lower().replace(" ", "").replace("_", "")
                    if "perday" in low or "requestsperday" in low or "daily" in low:
                        # wording chosen so PoolMind.ask closes this door for the day
                        raise RuntimeError(f"429 daily rpd limit reached: {raw}")
                    raise RuntimeError(f"429 rate limit: {raw}")
                raise RuntimeError(f"gemini HTTP {code}: {raw}")
            except genai_errors.ServerError as e:
                # 5xx from Google (503 "high demand" spikes are common on the
                # free tier and usually pass in minutes): wait and retry the
                # same call; if the spike outlasts the retries, hand PoolMind
                # a rate-limit-shaped error so it waits and rotates doors
                # instead of killing the run. (Learned 2026-11-26: Kaggle
                # version 1 died in Phase 2 on a single 503.)
                last_server_error = e
                if _attempt < 3:
                    time.sleep(30 * (2 ** _attempt))
        if resp is None:
            raise RuntimeError(
                f"429 rate limit: gemini 5xx after 4 tries: "
                f"{str(last_server_error)[:300]}")
        try:
            text = resp.text or ""
        except Exception:
            text = ""
        um = resp.usage_metadata
        pt = int(getattr(um, "prompt_token_count", 0) or 0) or len(prompt) // 4
        total = int(getattr(um, "total_token_count", 0) or 0)
        ct = int(getattr(um, "candidates_token_count", 0) or 0) \
            + int(getattr(um, "thoughts_token_count", 0) or 0)
        if total > pt:
            ct = total - pt
        if ct <= 0:
            ct = max(1, len(str(text)) // 4)
        return str(text), pt, ct
