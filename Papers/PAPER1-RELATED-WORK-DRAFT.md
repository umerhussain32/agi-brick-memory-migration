# Paper 1 — Related work (DRAFT, 2026-12-02)

Status: DRAFT for Umer to check. Fills section 5 ("Related work / venues — TO FILL")
of `PAPER-SKELETON.md`. Nothing submitted anywhere.

Plain-words draft, built only from papers read in full by at least one of the two
searches (Muse's deep search, 2026-12-02, and Umer's own search, 2026-12-02).
MemEvolve and Recuris were re-checked by Muse's own reading after Umer's search.

## The draft paragraph (paste-ready for the paper)

No published paper does the whole experiment. The field has three camps that never
join. One camp gives an agent a game world, memory, and self-rewriting, but the
rewriting happens in place, inside one fixed harness, and the memory is never
carried into a new self. A second camp lets an agent rewrite its own code, but
carries no learned memory across the rewrite. A third camp carries memory across
a model change, but the memory is moved unchanged by the experimenters, and the
successor is never tested with that memory against empty memory.

The closest papers, each read in full, are:

- **Continual Harness** (Karten et al., May 2026, arXiv:2605.09998). A Pokémon
  agent whose refiner rewrites its own prompts, skills, sub-agents and memory
  store, same model, frozen weights. It has a world, memory, and self-rewriting —
  but the rewriting is in place, mid-game, in the same format. There is no
  separate next-version self, no model-written converter, and no test of the
  same successor with carried memory against empty memory.
- **Self-Improvement Memory (SIM)** (Yu et al., arXiv:2611.18856). A harness
  optimizer's memory of its own edits, carried across models, with an
  empty-memory control. Closest on the memory side — but there is no learned
  game world, the memory is carried unchanged (no converter), and the control
  tests continued optimizing, not a successor's exam.
- **MemEvolve** (Zhang et al., ICML 2026, arXiv:2512.18746). A separate
  meta-evolver rewrites the code of an agent's memory modules. Each new
  architecture then fills its memory again from tasks, starting empty. It has
  memory and a form of self-rewriting, but no learned world, no converter
  carrying old memory into a successor, and no carried-vs-empty test of the
  same successor.
- **Goyal & Ray, "Does Your Agent's Memory Survive a Model Upgrade?"**
  (2026, arXiv:2609.05339). A writer model builds memory and a different reader
  model inherits it, on 48 synthetic histories, with a survival metric. It has
  memory and a controlled comparison — but no learned world, no self-rewrite,
  the migration is run by the researchers (no converter), and the baseline is
  the reader's own store, not an empty one.
- **Recuris** (Yu et al., 2026, arXiv:2608.24876). A fixed Meta-Agent patches
  only an agent's memory-control layer, inside a fixed harness. It has memory
  and a neutral-start vs evolved-memory comparison inside one harness — but no
  game world, no full self-rewrite (the paper says so itself), no converter,
  and no successor.
- **Tracing the Thoughts** (Wu et al., 2026, arXiv:2610.11450). Observes what
  an agent keeps across ARC-AGI-3 levels. It has a world and memory, but the
  harness is fixed — no self-rewrite, no converter, no control.
- **Code Is the Body (OurArk)** (Zhao & Zhao, 2026, arXiv:2607.28691). Agents
  create descendants with a fresh private-state boundary. It has versioned
  self-evolution, but descendants do not inherit memory, and humans keep merge
  authority.

Two parts of our experiment were found in **no paper at all**: (4) the model
itself writing the converter that moves its memory into its successor's new
format, and (5) the same self-written successor tested twice — with the carried
memory, and with empty memory.

## Coverage and honest gaps (for the paper's method note)

- Searched: arXiv, ACL Anthology, OpenReview, NeurIPS/ICLR proceedings,
  general web, **and** Google Scholar and Semantic Scholar searched directly
  (2026-12-02, closing the earlier gap).
- Scholar exact phrases run 2026-12-02: "migrated memory" "empty memory"
  agent — zero results; "self-written successor" agent memory — zero results;
  "memory survival" agent rewrite — 55 results, none matching.
- Gap that stays: IEEE Xplore, ACM, Springer and Wiley were not searched
  directly as databases. One combined query surfaced no pages from them.
  Do not claim full coverage of those venues.
- Papers read only in part or not opened (do not cite as read): "Are
  Self-Evolving Agents Continual Learners?" (abstract only); MOSS, Gödel
  Agent, STOP (snippets only); "Useful Memories Become Faulty When
  Continuously Updated by LLMs" (snippet only — but note: it reports that
  rewriting memory damages it while deletion does not, which matches what
  our runs suggest); Darwin Gödel Machine, Hyperagents, MemScope, Memento 3,
  Prime Agent, Self-Harness, Polaris, Memory Transfer Learning, Portable
  Agent Memory, Voyager, Reflexion, ExpeL, Generative Agents (not opened).

## What Umer still decides

- Whether this draft goes into Paper 1 as written, or shorter.
- The title pick for Paper 1 (three options in the skeleton) and yes/no on
  the draft abstract — both still open from 2026-12-02.
