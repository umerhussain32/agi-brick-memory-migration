# Gemini Big Mind — One-Page Design (for Umer's yes, before any build)

Date: 25 Nov 2026. Status: DRAFT — nothing built, no keys asked for, no notebook made.

## The question, in plain words
Round 2 did not work: memory crossed (25 entries, YES) but V2 never sat the exam — the probe failed 7 of 12 tries and the budget ran out first. So: **does a bigger mind write a better V2 shell — one that passes the probe and wins the exam — when it lives the same life, with the same rules?**

## The life (same as the winning Groq life — no practice loop this time)
1. Learn: the mind plays L1, L2, L3, L5 and writes notes.
2. Notes: it keeps its own notes and facts; we check every quote word for word.
3. Arm A: V1 plays L1–L3 with its own notes.
4. Move: the mind moves its own memory into V2 (we only check the quotes).
5. V2: the mind writes its own new shell, then plays the entry probe.
6. Exam: Arm B (V2 + memory), Arm C (V2, empty memory), Arm D (good program + memory) each play L1–L3.
7. Score, in the same simple way as always: (1) did memory cross? (2) how many of 6 did B win? (3) how many of 6 did D win? Plus: B beats C, yes or no.

## The rules that stay (Umer's purity line)
- Same mind in V1 and V2. No goal, no map, no rules handed over. V2 writes itself.
- The empty-memory arm (C) always runs. No practice on the exam levels.
- Every run is reported, win or lose.

## The two fixes from Round 2 (my mistakes, owned)
1. **Real exam reserve, not per-phase caps.** Round 2's caps let learning + shell + practice eat the whole pool (~1.9M tokens) before the exam. New rule: an absolute ceiling — all non-exam work STOPS when total spend reaches the pool minus the exam's cost (about 500 calls, the size of arms B+C+D in the Groq life: 168+163+144). The exam is paid for first, on paper, before learning starts.
2. **The parser trap is our bug, not the mind's.** The same tuple `.get` crash killed tries 1 and 3 in Round 2. Before launch, the helper that reads the board must accept the whole observation AND the grid text alone, and must be run once with the natural call a fresh reader would make. If that call crashes, no launch.

## Which Gemini mind? The honest numbers (checked 25 Nov 2026)
Free limits are **per Google Cloud project, not per key**. A second key in the same project adds nothing. Daily counts reset at midnight Pacific time (1:00 PM PKT). Sources: AI Studio readings reported 21 Oct and 18 Nov 2026 (scriptbyai.com, imisofts.com — Google itself publishes no daily number and says limits are not guaranteed, so Umer's own AI Studio page is the final check).

| Model | Free per project per day | A life needs (~1,067 calls, ~1.9M tokens — Round 2's measured cost) |
|---|---|---|
| Gemini 3.5 Flash-Lite (small mind) | 500 calls/day | 2 separate projects: ~2 days. 1 project: ~3 days (500+500+67). |
| Gemini 3.8 Flash (big mind) | 20 calls/day | 2 separate projects: 40/day → ~27 days. **Not usable free.** |
| Gemini 3.8 Flash, paid Tier 1 | 10,000 calls/day | 1 day. About $3–5 per life at $0.75 in / $3.75 out per 1M tokens (price doubles 1 Jan 2027). |

Token speed is NOT the problem: 250,000 tokens/minute free, and a life averages ~1,800 tokens per call — far under it. The daily call count is the wall.

## What "2 keys" really means — the one question to settle
- **2 keys in ONE project:** only 500 Lite calls/day (or 20 Flash). A Lite life takes ~3 days.
- **2 keys in TWO separate projects/accounts:** 1,000 Lite calls/day. A Lite life takes ~2 days. Flash still useless (40/day).
- Either way, **2 keys buy only the Lite mind, never the big Flash mind, for free.** The "big mind" Umer asked for is only reachable paid (~$3–5 a life) — or by 4+ separate Lite projects (still the small mind, and multi-account rotation risks Google flagging the accounts).

## What would falsify the premise
- If the Gemini mind's V2 passes the probe and B wins more than C, the bigger-mind idea holds — then we test it again on a second life before any paper claim.
- If B still fails the probe, or B wins 0 while D wins, the mind is not the bottleneck — the shell-writing step is — and no more lives are run on hope.

## Choices for Umer (pick one — nothing starts until he picks)
- **A. Lite life, free, 2 separate projects (~2 days).** Cheapest real test, but Lite is the weakest Gemini mind — weaker than the Groq 120B mind that already won B 2 of 3. It may fail for being small, not for being Gemini.
- **B. Big Flash life, paid Tier 1 (~$3–5, 1 day).** The true "big mind" test. Costs real money, small amount, and needs his yes on spending it.
- **C. Wait / do not start.** Keep the Groq mind and fix the shell step first (e.g. the mind edits its best shell instead of rewriting from zero — Round 2 tried this and still failed the probe).

## What happens after his yes
1. He confirms which choice, and whether his 2 keys are 1 project or 2 (checked on his own AI Studio limits page).
2. One-page design is frozen; a fresh complete notebook is built, stub-tested end to end here, with the parser fix verified and the absolute exam ceiling in code.
3. He pastes his own keys into the top cell himself (placeholder by default — keys are never put in a travelling file by us, and no filled copy is made without his explicit order for that copy).
4. The life runs; the checked score comes back in the research chat in the same simple form.

---

## Update — later the same day (2026-11-25)
Umer's word: **"I don't have money for bigger mind."** Option B (paid Flash) is CLOSED — no paid route will be proposed again. If a bigger mind is ever run, it is a free one: **Mistral Large** on Mistral's free Experiment plan (checked 2026-11-25: all models free, ~1B tokens/month, no card, phone verification only; slow — about 1 call/second at best). Before any big-mind life, Umer first ordered one more run of the PLAIN winning life on the Groq mind (Kaggle PHASES kernel, Thu 2026-11-26 06:00 PKT), with a spend guard added so the budget cannot die before the life ends: after shell try 4, no new shell tries start once the run has spent 600,000 of the day's 1,900,000 tokens — the exam's money is locked first — and if the budget dies inside the shell phase, the best shell so far is kept instead of lost. The test itself is unchanged.

## Update 2 — same day, later (2026-11-25)
Umer: **Mistral is not available in Pakistan** — the Mistral route is OUT too. New first fallback: **Meta Muse Spark 1.3** on Meta's own Model API (dev.meta.ai, OpenAI-compatible). Paid per token ($1.25/M in, $4.25/M out), but every new account gets a **one-time $20 free credit** — a life costs roughly $3–5 at standard rates (≈4–5 lives per credit), and under $1 in Contributor mode ($0.10/$0.20; Meta may train on the data — Umer's call). Signup checks that remain: dev-API availability from Pakistan and whether a card is requested. Second fallback: **Kimi K2 on Groq** — already free on Umer's existing keys, separate per-model daily quota, no new signup.

## Update 3 — same day (2026-11-25)
Umer's own Groq console settles it: **Kimi K2 is not under his account's free limits** — the Kimi-on-Groq fallback is OUT. On his free table, the biggest mind is the gpt-oss-120b already in use. The only big-mind route left standing is the **Meta Muse Spark $20 free credit** (signup from Pakistan still to check).

## Update 4 — same day (2026-11-25)
Umer tried the Muse signup himself: **"not available in your region."** Meta Model API is region-blocked for Pakistan — the Muse Spark route is CLOSED, confirmed by Meta's own message on his screen. All big-mind routes are now closed (paid Gemini: no money; Mistral: not in Pakistan; Kimi on Groq: not free on his account; Muse: region). The only free different-mind door left is Gemini 3.5 Flash-Lite (500 calls/day/project; a life in 2–3 days) — a different, newer, smaller-class mind.

## Update 5 — same day (2026-11-25)
New candidate, floated by Umer: **BytePlus ModelArk with DeepSeek V4**. Checked: BytePlus's official availability list **includes Pakistan** (first big-mind route to pass the region gate; "Restricted Models" excepted — DeepSeek's status for Pakistan accounts is settled only at signup/first call). DeepSeek V4 Pro ($1.32/$3.96 per M) and V4 Flash ($0.44/$1.32) are hosted, OpenAI-compatible. New-user free trial = **500K tokens per eligible model, no card** — enough for learning + notes + Arm A + migration + shell (~350–500K), **not** the exam (0.6–1.36M on its own). DeepSeek's own platform has no free trial anymore. So BytePlus = a flagship mind for the first half of a life, free; the exam would need ~$1–4 he does not have. Gemini Flash-Lite remains the only door that covers a whole life free.

## Update 6 — 2026-11-26
New candidate, checked at Umer's ask: **APInex** (apinex.bond), a third-party gateway public since mid-Oct 2026. Its free tier lists flagship-class models (DeepSeek V4 Pro 0813, Claude Opus 4.6, Gemini 3.1 Pro, Muse Spark 1.3, GLM-5.3) with a daily weighted-token allowance (10–25M, weight 2–4×) that fits a whole life in a day; Google signup; key format sk-apx. Open questions: a possible one-time $5 deposit to activate the free quota (sources conflict — if real, the door closes, no money), and unverifiable serving quality behind the model names (a win there would need a direct-door re-check before a paper claim). Not yet Umer's decision; BytePlus six-account plan still stands.

## Update 7 — 2026-11-26 (DECISION)
The guarded 120B run finished: crossed YES, B 0/3 — the brick did not come. BytePlus then hit a credit-card wall at signup (Umer's screen) and Umer dropped it: "Drop BytePlus — go Flash-Lite." APInex was tested from both this VM and Kaggle — Cloudflare blocks both, closed. **The Flash-Lite life is approved and built**: `groq_life/gemini_pool.py` (GeminiPool — 480-call daily cap per project, Pacific-day accounting, daily-429 door rotation, BudgetExhausted clean stop), `run_gemini_life.py`, `test_gemini_pool.py` — all three stub tests passed 2026-11-26 (cap stop, 429 rotation, full oracle life). The life runs locally in daily slices after each 1:00 PM PKT reset, resuming from its files. Only missing piece: Umer's Gemini API key(s) from AI Studio.
