# Publication Plan — Research on Self-Rewriting Agent Memory

**Student:** Umer Hussain, BS Data Science (5th semester), GDC Sarai Saleh
**Date:** 2 December 2026

## The research in short

A small AI model (Gemini Flash-Lite, weights frozen) learns a grid world whose
rules are hidden from it. It writes down what it learns as memory notes, audits
those notes against its own record, then writes its own next version (new
program code, same mind), converts its memory into the new version's format,
and carries it across. The new self is then examined in a silent version of
the world against the same program with empty memory. The question is simple:
can a machine improve itself without forgetting what it learned?

Results so far: the very first crossing attempts, on the small local
models of day 1, FAILED — entries were dropped, emptied or reshaped. The
gate design was built to fix exactly that, and since the gates, the memory
has crossed safely in every completed life, under every model tried — from
the day-1 local Qwen models (7B, then 14B and 32B) to Groq 120B and Gemini
Flash-Lite: 9 of 9 lives in World 1 and 8 of 8 in the harder, silent
World 2. The new self beat the empty-memory self in 3 of 9 lives in World 1
and 2 of 8 lives in World 2 — so the crossing is proved, but "the memory
helps" is shown, not yet proven. Experiments are continuing (one life per
day; from Life 8 each test is repeated 3 times to remove luck).

## The three-paper plan

### Paper 1 — Conference / workshop paper (to write first)
**Topic:** The whole brick — the live, remember, audit, rewrite, carry, exam
protocol — and, as its proved result, the memory crossing.
**Claim:** Memory crossing is proved — from day 1, under all models. The
paper tells the true arc: the first attempts, on the smallest local models,
failed to carry the memory across; the gates (fixed checks on the crossing)
were built from those failures; and from then on the crossing held in every
completed life, on every model — the day-1 Qwen series (7B, 14B, 32B),
Groq 120B, and Gemini Flash-Lite, in both worlds. Only runs backed by saved
files are counted.
**Status:** Skeleton ready; drafting can start now.
**Route:** A workshop or short conference paper (4–10 pages). Also posted on
arXiv (free) in the same week, so the idea is date-stamped under my name.
Cost: conferences normally charge no publishing fee.

### Paper 2 — Journal paper (to write second)
**Working title:** "Crossed, But Did It Help? Every Life, Every Failure,
Every Fix of an Agent That Rewrites Itself" (chosen by Umer, 2026-12-02,
merging his two picks).
**Topic:** What we built and what we found — the complete record of ALL
lives and ALL runs ever made in this research, including failures: the 13
standalone lineages, the World 1 lives and improved rounds, the World 2
lives, the signs run, and the Groq side-life.
**Contents:** Both worlds, all lives, the failure ledger, and the main
findings: an audit flaw that once marked a false rule as proved (and its fix),
a new program that passed every test gate and still scored zero because it
froze against a wall (Life 8), and a "gem" object whose use the model has
never discovered in eight lives.
**Conclusion allowed by the data right now:** memory crossing is solved;
whether the carried memory helps is still open. No stronger claim will be made.
**Route:** A journal that charges no fee (target: TMLR, which charges authors
nothing and judges correctness). This paper will properly extend and cite
Paper 1, as journal rules require.

### Paper 3 — The verdict paper (when the question is settled)
**Topic:** Either we got that brick, or we did not.
**Contents:** The final answer to the main question — does the carried
memory help the new self win? — decided by the long run of lives under the
repeated (3-times) measuring. About ten straight wins for the memory self
would leave luck as roughly a 5-in-100 explanation and settle it one way;
a settled pattern of ties and losses settles it the other way. This paper
reports whichever answer the data gives.
**Status:** Waiting on data. Life 9 is running now.

## Honest notes

- All results are backed by saved run files; every number in these papers can
  be traced to a file.
- AI assistance: Muse (Meta's AI) helped with code, analysis and drafting.
  The experiment's design, rules and decisions are mine, and I take full
  responsibility for every claim. This assistance will be declared in each
  paper, as the venues require.

I request your kind guidance on this plan.
