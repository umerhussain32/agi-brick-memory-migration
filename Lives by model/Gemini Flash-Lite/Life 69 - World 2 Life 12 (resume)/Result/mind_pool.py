"""PoolMind - the same mind (gpt-oss-120b) behind many free doors.

One life, ONE model: openai/gpt-oss-120b, served by Groq (per-key free
tier) and by Cloudflare Workers AI (@cf/openai/gpt-oss-120b, free daily
Neurons). Same open weights on both hosts - the hosts are just doors.
Keys rotate ONLY when a door's daily free budget is spent; rotation is
checked before every call, usage is persisted per key per UTC day in
usage_pool.json, and when every door is spent the pool raises
BudgetExhausted so the life stops cleanly and resumes tomorrow.

Keys file (keys.json next to this file, or $AGI_BRICK_KEYS_FILE):
    {"groq_keys": ["gsk_...", "..."],
     "cloudflare": {"account_id": "...", "api_token": "..."}}
Env fallbacks: GROQ_API_KEY (single key), CF_ACCOUNT_ID + CF_API_TOKEN.
Key VALUES are never logged or written anywhere except keys.json itself.

Budgets (a little under the reported free tiers, per key, per UTC day):
- Groq:       950 calls and 190,000 tokens   (reported: 1,000 req / 200K tok)
- Cloudflare: 9,500 Neurons                  (free allocation: 10,000/day)
  Neurons for gpt-oss-120b (Cloudflare pricing page, Nov 2026):
  31,818 per 1M input tokens, 68,182 per 1M output tokens.
"""
import json, os, re, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

from agi_brick_groq import BudgetExhausted

# httpx (under the Groq client) cannot parse bracketed/raw IPv6 entries in
# NO_PROXY and dies before any call. Keep only simple host/IPv4 entries;
# api.groq.com is not in NO_PROXY, so Groq traffic still uses the proxy.
for _v in ("no_proxy", "NO_PROXY"):
    if _v in os.environ:
        _keep = [e for e in os.environ[_v].split(",")
                 if e and ":" not in e and "[" not in e]
        os.environ[_v] = ",".join(_keep) or "localhost"

GROQ_MODEL = os.getenv("AGI_BRICK_GROQ_MODEL", "openai/gpt-oss-120b")
CF_MODEL = os.getenv("AGI_BRICK_CF_MODEL", "@cf/openai/gpt-oss-120b")
GROQ_CALL_CAP = int(os.getenv("AGI_BRICK_GROQ_CALL_CAP", "950"))
GROQ_TOKEN_CAP = int(os.getenv("AGI_BRICK_GROQ_TOKEN_CAP", "190000"))
CF_NEURON_CAP = int(os.getenv("AGI_BRICK_CF_NEURON_CAP", "9500"))
CF_IN_NEURONS = 31818 / 1_000_000    # per input token
CF_OUT_NEURONS = 68182 / 1_000_000   # per output token
MIN_INTERVAL = float(os.getenv("AGI_BRICK_MIN_INTERVAL", "2.4"))
DAILY_WORDS = ("per day", "tpd", "rpd", "daily", "3036")


def load_keys():
    path = Path(os.getenv("AGI_BRICK_KEYS_FILE",
                          Path(__file__).parent / "keys.json"))
    data = {}
    if path.exists():
        data = json.loads(path.read_text())
    doors = []  # (label, provider, secret-dict)
    groq = [k for k in data.get("groq_keys", []) if k and not k.startswith("PUT-")]
    if not groq and os.getenv("GROQ_API_KEY"):
        groq = [os.environ["GROQ_API_KEY"]]
    for i, k in enumerate(groq, 1):
        doors.append((f"groq-{i}", "groq", {"api_key": k}))
    cf = data.get("cloudflare") or {}
    account_id = cf.get("account_id") or os.getenv("CF_ACCOUNT_ID", "")
    api_token = cf.get("api_token") or os.getenv("CF_API_TOKEN", "")
    if account_id and api_token and not account_id.startswith("PUT-"):
        doors.append(("cloudflare", "cloudflare",
                      {"account_id": account_id, "api_token": api_token}))
    return doors


class PoolMind:
    """Same interface as GroqMind (ask / model_fn / default_tag)."""

    def __init__(self, out, transport=None, doors=None):
        self.out = Path(out)
        self.out.mkdir(parents=True, exist_ok=True)
        self.doors = doors if doors is not None else load_keys()
        if not self.doors:
            raise RuntimeError("No API keys found. Create keys.json (see keys.json.example) "
                               "or set GROQ_API_KEY / CF_ACCOUNT_ID + CF_API_TOKEN.")
        self.transport = transport or self._real_transport
        self.calls = 0
        self.default_tag = "step"
        self.max_rest_wait = 900   # seconds one ask may spend waiting out door rests
        self._last = {}   # label -> last call time (per-door pacing)
        self.usage_file = self.out / "usage_pool.json"
        self.usage = json.loads(self.usage_file.read_text()) if self.usage_file.exists() else {}

    # ------------------------------------------------------------ usage
    def _today(self):
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def _day(self):
        return self.usage.setdefault(self._today(), {})

    def _door_usage(self, label):
        return self._day().setdefault(label, {"calls": 0, "tokens": 0, "neurons": 0.0})

    def _save_usage(self):
        self.usage_file.write_text(json.dumps(self.usage, indent=1))

    def pool_status(self):
        rows = []
        for label, provider, _ in self.doors:
            u = self._door_usage(label)
            cap = f"{GROQ_TOKEN_CAP} tokens" if provider == "groq" else f"{CF_NEURON_CAP} neurons"
            rows.append(f"{label}: {u['calls']} calls, tokens {u['tokens']}, "
                        f"neurons {u['neurons']:.0f} (cap {cap})")
        return rows

    # ------------------------------------------------------------ fit
    def _fits(self, label, provider, est_tokens, max_tokens):
        u = self._door_usage(label)
        if provider == "groq":
            return u["calls"] < GROQ_CALL_CAP and u["tokens"] + est_tokens <= GROQ_TOKEN_CAP
        est_neurons = est_tokens * CF_IN_NEURONS + max_tokens * CF_OUT_NEURONS
        return u["neurons"] + est_neurons <= CF_NEURON_CAP

    def _exhaust(self, label, provider):
        u = self._door_usage(label)
        if provider == "groq":
            u["tokens"] = GROQ_TOKEN_CAP
        else:
            u["neurons"] = float(CF_NEURON_CAP)
        self._save_usage()

    # ------------------------------------------------------------ transports
    def _real_transport(self, label, provider, secret, prompt, max_tokens, temperature, tag):
        if provider == "groq":
            from langchain_groq import ChatGroq
            kw = {}
            if tag in ("step", "step2"):
                kw["reasoning_effort"] = "low"
            llm = ChatGroq(model=GROQ_MODEL, api_key=secret["api_key"],
                           temperature=temperature, max_tokens=max_tokens,
                           default_headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}, **kw)
            resp = llm.invoke(prompt)
            text = resp.content
            if isinstance(text, list):
                text = "".join(str(x.get("text", x)) if isinstance(x, dict) else str(x) for x in text)
            um = getattr(resp, "usage_metadata", None) or {}
            pt = int(um.get("input_tokens") or len(prompt) // 4)
            ct = int(um.get("output_tokens") or max(1, len(str(text)) // 4))
            return str(text), pt, ct
        # Cloudflare Workers AI, OpenAI-compatible endpoint
        url = (f"https://api.cloudflare.com/client/v4/accounts/"
               f"{secret['account_id']}/ai/v1/chat/completions")
        body = json.dumps({"model": CF_MODEL,
                           "messages": [{"role": "user", "content": prompt}],
                           "max_tokens": max_tokens,
                           "temperature": temperature}).encode()
        req = urllib.request.Request(url, data=body, method="POST", headers={
            "Authorization": f"Bearer {secret['api_token']}",
            "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"cloudflare HTTP {e.code}: {e.read().decode()[:300]}")
        data = data.get("result") or data
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        text = msg.get("content") or ""
        um = data.get("usage") or {}
        pt = int(um.get("prompt_tokens") or len(prompt) // 4)
        ct = int(um.get("completion_tokens") or max(1, len(str(text)) // 4))
        return str(text), pt, ct

    # ------------------------------------------------------------ the ask
    def _door_order(self):
        """Door preference order for the next call. Default: file order -
        doors are drained one at a time (the Groq pool's shape). A subclass
        may override to spread calls across doors (GeminiPool does: its
        free tier caps requests per MINUTE per project, so rotation is
        what lifts the run's effective RPM)."""
        return list(self.doors)

    def _rest_until(self, label):
        """Epoch when a temporarily rested door may be tried again, or
        None. Base pools never rest a door (a daily limit closes it for
        the day in _exhaust); GeminiPool overrides this."""
        return None

    def _budget_message(self, saw_daily, last_error):
        """The honest stop message for a dead ask. 'Daily budget spent'
        is only said when the evidence says so: a door actually hit
        daily wording inside this ask, or every door's recorded use is
        at its cap. Otherwise the run stopped because the doors would
        not answer after retries - a rate limit, not a spent day.
        (2026-12-06: Life 12's resume printed 'daily budget spent'
        after 42 calls with 2 doors loaded; the doors had used 9-19
        of their 480 calls. The message blamed the wrong thing.)"""
        status = "; ".join(self.pool_status())
        if saw_daily:
            return ("every door's daily free budget is spent "
                    f"({status})")
        # A door is spent when it no longer fits even a zero-token ask
        # and is not merely resting. Only claim the day is spent when
        # EVERY door is spent that way.
        spent = []
        for label, provider, _ in self.doors:
            if self._rest_until(label):
                spent.append(False)
            else:
                spent.append(not self._fits(label, provider, 0, 0))
        if spent and all(spent):
            return ("every door's daily free budget is spent "
                    f"({status})")
        return ("no door could answer this ask after retries "
                f"(last errors were rate limits, not the daily cap; "
                f"last error: {last_error[:120]}; {status})")

    def ask(self, prompt, tag="step", max_tokens=160, temperature=0.1):
        est = len(prompt) // 4 + max_tokens
        tried = set()
        waited = 0.0
        rounds = 0       # full retry rounds after every door errored once
        errors = {}      # label -> 429 count inside this ask
        saw_daily = False  # a door hit daily wording inside this ask
        last_error = ""  # the last error's wording, for an honest stop message
        while True:
            door = None
            for label, provider, secret in self._door_order():
                if label not in tried and self._fits(label, provider, est, max_tokens):
                    door = (label, provider, secret)
                    break
            if door is None:
                # No door fits right now. If some doors are only RESTING
                # (a short set-aside, see GeminiPool._exhaust), wait for
                # the earliest rest to end and try again - bounded, so a
                # truly spent day still stops the run cleanly.
                now = time.time()
                rests = [t for t in (self._rest_until(l) for l, _, _ in self.doors)
                         if t and t > now]
                if rests and waited < self.max_rest_wait:
                    nap = min(rests) - now + 1.0
                    waited += nap
                    time.sleep(nap)
                    tried.clear()   # the rested doors are the tried ones
                    continue
                # Every door errored once in this ask on a RATE limit
                # (not daily wording): the doors are only burst-limited
                # for a minute, not spent for the day. Rest them briefly
                # and retry the whole ask - at most 2 rounds - before
                # giving up. (2026-12-06: Life 12's resume died here
                # after 42 calls with 2 doors; the old code raised at
                # once and blamed the daily budget.)
                if errors and rounds < 2:
                    rounds += 1
                    nap = 30.0
                    print(f"[pool] all doors rate-limited in this ask - "
                          f"resting {nap:.0f}s and retrying (round {rounds}/2)")
                    time.sleep(nap)
                    tried.clear()
                    errors.clear()
                    continue
                self._save_usage()
                raise BudgetExhausted(self._budget_message(saw_daily, last_error))
            label, provider, secret = door
            wait = MIN_INTERVAL - (time.time() - self._last.get(label, 0.0))
            if wait > 0:
                time.sleep(wait)
            self._last[label] = time.time()
            t0 = time.time()
            try:
                text, pt, ct = self.transport(label, provider, secret, prompt,
                                              max_tokens, temperature, tag)
                if not str(text).strip():
                    # a reasoning model can spend the whole budget thinking and
                    # return nothing - retry once with real room before giving up
                    text, pt2, ct2 = self.transport(label, provider, secret, prompt,
                                                    min(1200, max_tokens * 3), temperature, tag)
                    pt, ct = pt + pt2, ct + ct2
                u = self._door_usage(label)
                u["calls"] += 1
                u["tokens"] += pt + ct
                if provider == "cloudflare":
                    u["neurons"] += pt * CF_IN_NEURONS + ct * CF_OUT_NEURONS
                self.calls += 1
                self._save_usage()
                self._log(tag, label, "ok", t0, pt + ct, "")
                return str(text)
            except Exception as e:
                self._log(tag, label, "error", t0, 0, str(e)[:200])
                msg = str(e).lower()
                if any(w in msg for w in DAILY_WORDS) and ("429" in msg or "rate" in msg
                                                           or "3036" in msg or "limit" in msg):
                    print(f"[{label}] daily-wording limit hit - door set aside, rotating")
                    saw_daily = True
                    last_error = str(e)[:200]
                    self._exhaust(label, provider)
                    tried.add(label)
                    continue
                if "429" in msg or "rate limit" in msg or "rate_limit" in msg:
                    last_error = str(e)[:200]
                    if errors.get(label, 0) == 0:
                        # First 429 on this door inside this ask: wait the
                        # short burst delay, then RETRY THE SAME DOOR.
                        # The old code marked it tried here, so the retry
                        # the comment promised never happened - with 2
                        # doors loaded, two 429s killed the whole ask.
                        delay = 5.0
                        m = re.search(r"retry[- ]after[: ]+([0-9.]+)", msg)
                        if m:
                            delay = max(delay, float(m.group(1)))
                        print(f"[{label}] 429 - waiting {delay:.0f}s, one retry")
                        time.sleep(delay)
                        errors[label] = 1
                        continue
                    # Second 429 on this door inside one ask: set it
                    # aside and rotate; the door-is-None branch retries
                    # the whole ask after a rest, up to 2 rounds.
                    print(f"[{label}] 429 again - rotating to another door")
                    tried.add(label)
                    continue
                raise

    def _log(self, tag, label, status, t0, tokens, error):
        with (self.out / "api_calls.jsonl").open("a", encoding="utf8") as f:
            f.write(json.dumps({"time": time.time(), "door": label, "tag": tag,
                                "status": status, "tokens": tokens,
                                "elapsed": round(time.time() - t0, 2), "error": error}) + "\n")

    def model_fn(self, prompt, max_new_tokens=160, temperature=0.1, tag=None):
        """Adapter with the exact shape our shells call."""
        return self.ask(prompt, tag=tag or self.default_tag,
                        max_tokens=max_new_tokens, temperature=temperature)
