# Track 2 Deep Meta-Research: Institutional Research Architectures & Scientific Verification Benchmarks

**Prepared for:** Research by Agent (RBA-Lab) — Antigravity 2.0 Institutional Design  
**Date:** 2026-11-26  
**Epistemic Standard:** All empirical claims, metrics, dates, arXiv IDs, DOIs, and URLs in Sections 1–4 are **Verified Facts** directly observed in primary paper HTML/abstracts, official engineering posts, GitHub repositories, or live OpenAlex/Crossref API responses during this session. Section 5 translates these verified findings into **Inferences & Architectural Recommendations** for Antigravity 2.0. Unverified or externally unconfirmed items are marked explicitly.

---

## Executive Summary

Frontier multi-agent research architectures from **Google DeepMind** (`arXiv:2502.18864`) and **Anthropic** (`anthropic.com/research/multi-agent-research-system`) establish two complementary paradigms for institutional-grade AI research:

1. **Test-Time Hypothesis Evolution & Adversarial Selection (Google DeepMind AI Co-Scientist):** Uses an asynchronous task queue supervised by a `Supervisor` agent over six specialized worker roles (`Generation`, `Reflection`, `Ranking`, `Proximity`, `Evolution`, `Meta-review`) and an Elo-rated tournament (initial Elo = 1200) to evolve and filter hypotheses without weight updates. Validated in wet-lab AML drug repurposing (KIRA6 $\text{IC}_{50} = 13\text{ nM}$ in KG-1; Binimetinib $\text{IC}_{50} = 7\text{ nM}$), human hepatic organoid liver fibrosis targets, and *in silico* antimicrobial resistance discovery.
2. **Parallel Orchestrator-Worker Compression & Provenance Separation (Anthropic Multi-Agent Research System):** Uses a `LeadResearcher` (Claude Opus 4) spawning parallel `Subagent` workers (Claude Sonnet 4) with isolated context windows, external memory persistence beyond 200k tokens, direct-to-filesystem artifact handoffs (avoiding the "game of telephone"), automated MCP tool-description optimization (-40% completion time), and a dedicated post-synthesis `CitationAgent`. Outperforms single-agent Opus 4 by **90.2%** on internal research evals at **~15x** the token cost of standard chat.

However, **nine independent benchmarks** (`PaperBench`, `MLE-bench`, `CORE-Bench`, `LAB-Bench`, `BixBench`, `ScienceAgentBench`, `RE-Bench`, `Scientist-Bench`, `ResearchClawBench`) and **two systematic audits** (`arXiv:2608.05179`, `arXiv:2502.14297`) expose a severe **Verification Gap**:
- Frontier agents score **16.9%–26.6%** on end-to-end research replication/discovery benchmarks (`PaperBench` 21.0%, `MLE-bench` 16.9% `pass@1`, `CORE-Bench Hard` 21.48%, `BixBench` 17% open-answer, `ResearchClawBench` 21.5/100 vs. 50-point paper-match anchor).
- Across 24 runnable AI scientist systems audited in `arXiv:2608.05179`, **83%** release code, but only **38%** release seeds/execution traces, only **38%** report any novelty-verification method (with **0%** reporting independent validation of that check), and **0 of 9** closed-loop L4 systems demonstrate an externally validated in-loop oracle.

**Core Institutional Mandate for Antigravity 2.0:** Generation is no longer the bottleneck; **independent, auditable verification is.** Antigravity 2.0 must enforce deterministic pre-registration, separated generator/verifier/citation roles, mandatory negative controls and multiple-testing guardrails, live Crossref/OpenAlex retraction screening, and full execution-trace provenance ledgers.

---

## 1. Google DeepMind AI Co-Scientist

**Primary Source:** Gottweis, Weng, Daryin, et al. (51 authors), *"Accelerating scientific discovery with Co-Scientist"*, `arXiv:2502.18864` (2025-02-26), `https://arxiv.org/abs/2502.18864` (verified via arXiv abstract and full HTML `2502.18864v1`).

### 1.1 System Architecture (Verified Facts)

Built on **Gemini 2.0** (designed as model-agnostic), the Co-Scientist system comprises four architectural layers:
1. **Natural Language Interface:** Scientists submit research goals (from short prompts to tens of thousands of tokens / hundreds of PDFs) and laboratory constraints, which are parsed into a **Research Plan Configuration** specifying evaluation attributes (e.g., novelty, experimental feasibility, whether exclusively novel hypotheses are required). Experts can also inject feedback or their own hypotheses mid-run.
2. **Asynchronous Task Framework:** Specialized agents execute as worker processes in a continuous, asynchronous, configurable task queue managed by a `Supervisor` agent.
3. **Persistent Context Memory:** Periodically stores system state, hypothesis pools, reviews, tournament rankings, and Supervisor summary statistics, enabling multi-horizon reasoning and fault-tolerant restarts.
4. **Coalition of 7 Roles (`Supervisor` + 6 Specialized Worker Agents):**

| Agent Role | Core Mechanism & Responsibilities (Verified from Section 3.3) |
| :--- | :--- |
| **Supervisor** | Parses the research plan configuration; initiates and manages the asynchronous worker task queue; periodically computes summary statistics (hypotheses generated/reviewed, tournament progress, methodology effectiveness such as Generation vs. Evolution yield); dynamically assigns weights and compute budgets to specialized agents and writes state to context memory. |
| **Generation** | Produces initial focus areas, hypotheses, and research proposals via four techniques: (1) iterative web-search literature exploration, (2) simulated multi-turn scientific debates (self-critique/self-play), (3) iterative testable assumption/sub-assumption identification, and (4) research expansion guided by prior Meta-review overviews. |
| **Reflection** | Acts as peer reviewer and factual/novelty filter across **six distinct review modes**: (1) *Initial review* (no external tools, fast triage of flawed/non-novel ideas + preliminary ethics/safety check), (2) *Full review* (web-search grounded correctness, quality, and novelty), (3) *Deep verification review* (decomposes hypotheses into fundamental sub-assumptions, decontextualizes, and evaluates independently for invalidating errors), (4) *Observation review* (tests whether hypothesis explains long-tail prior experimental anomalies), (5) *Simulation review* (step-wise mental simulation of mechanism/experiment to spot failure scenarios), and (6) *Recurrent/tournament review* (incorporates tournament patterns and human scientist critiques). |
| **Ranking** | Orchestrates the **Elo-based tournament** via pairwise comparisons and simulated scientific debates to prioritize compute allocation and produce an ordered hypothesis list for scientists. |
| **Proximity** | Asynchronously computes semantic similarity between hypotheses and constructs a **proximity graph** for clustering, de-duplication, diverse landscape exploration, and tournament match pairing. |
| **Evolution** | Continuously creates *new* candidate hypotheses (never mutating/overwriting top-ranked originals so flawed edits cannot corrupt winners) using **six refinement operators**: (1) enhancement through literature grounding, (2) coherence/practicality/feasibility repair, (3) inspiration from top-ranked hypotheses, (4) combination of multiple top hypotheses, (5) simplification for easier experimental verification, and (6) out-of-box divergent generation. |
| **Meta-review** | Operates on tournament state to synthesize recurring patterns across all reviews and debates into a **meta-review critique** appended to future agent prompts—enabling **learning without backpropagation/RL** (e.g., ensuring 100% of future Reflection reviews check blood-brain barrier permeability in ALS after 90% caught it individually). Also generates **Research Overviews** (optionally via constrained decoding into NIH Specific Aims Page format) and **Research Contacts** (identifying domain experts from literature). |

### 1.2 Elo Tournament Mechanics & Compute Scaling (Verified Facts)

- **Initialization & Matchmaking:** Newly added hypotheses receive an initial **Elo rating of 1200**. To manage compute cost, the `Ranking` agent prioritizes matches using two heuristics: (1) pairing similar hypotheses via the `Proximity` agent's graph, and (2) prioritizing newer and top-ranking hypotheses.
- **Tiered Debate Intensity:** Top-ranked hypotheses compete in **multi-turn scientific debates** (mitigating ordering bias and focusing on novelty, correctness, and testability), whereas lower-ranked hypotheses undergo **single-turn pairwise comparisons**.
- **GPQA Diamond Concordance:** Framing GPQA Diamond questions as research goals (with Elo auto-evaluation blinded to ground truth), higher Elo buckets monotonically tracked higher accuracy against ground truth, with the top-Elo-ranked Co-Scientist answer achieving **78.4% top-1 accuracy**.
- **Test-Time Compute Scaling:** Across **203 research goals** curated up to 2025-02-03, partitioning generated hypotheses into 10 temporal buckets showed continuous upward trends in both maximum Elo and mean top-10 Elo as test-time compute scaled.

### 1.3 Validated Wet-Lab & Dry-Lab Case Studies (Verified Facts)

1. **Acute Myeloid Leukemia (AML) Drug Repurposing (Wet-Lab *In Vitro*):**
   - *Expert-selected tier (5 of 30 top-ranked candidates):* Binimetinib, Pacritinib, Cerivastatin, Pravastatin, and Dimethyl fumarate (DMF). **Binimetinib** (MEK1/2 inhibitor), **Pacritinib** (JAK2/FLT3 inhibitor), and **Cerivastatin** inhibited MOLM-13 AML cell viability; **Binimetinib achieved an $\text{IC}_{50}$ as low as $7\text{ nM}$**.
   - *Autonomous novel tier (no prior AML preclinical/clinical evidence, no DepMap/human input during generation):* Experts selected top 3 candidates (**Nanvuranlat, KIRA6, Leflunomide**) for testing. **KIRA6** (IRE1$\alpha$ inhibitor) inhibited cell viability across all three AML lines in the nanomolar range: **KG-1 ($\text{IC}_{50} = 13\text{ nM}$)**, **MOLM-13 ($\text{IC}_{50} = 517\text{ nM}$)**, and **HL-60 ($\text{IC}_{50} = 817\text{ nM}$)**.
2. **Liver Fibrosis Target Discovery (Wet-Lab Human Hepatic Organoids):**
   - Experts selected 3 of 15 top-ranked proposals targeting epigenetic modifiers in myofibroblast generation. Using TGF-$\beta$-stimulated human hepatic organoids with live-cell fluorescence imaging (against untreated normal control and TGF-$\beta$ inhibitor positive control), drugs targeting **2 of the 3 epigenetic modifiers** showed significant anti-fibrotic activity without cellular toxicity, including **one FDA-approved drug** for another indication. *(Note: Specific compound names for liver fibrosis were deferred to an upcoming technical report in `2502.18864v1` Section 4.6; secondary search summaries mention vorinostat/SAHA in Stanford organoid work, which is marked unverified in the primary arXiv text itself).*
3. **Antimicrobial Resistance — cf-PICI Host-Range Mechanism (*In Silico* vs. Co-Timed Unpublished Wet-Lab):**
   - Given a 1-page prompt and 2 prior papers (original cf-PICI discovery and phage-satellite detection), Co-Scientist independently proposed as its **top-ranked hypothesis in 2 days** that **capsid-forming phage-inducible chromosomal islands (cf-PICIs)** interact with **diverse phage tails** to expand their host range across species (e.g., *E. coli* and *K. pneumoniae*), recapitulating unpublished findings from an independent, co-timed peer-reviewed experimental study.

### 1.4 Documented Limitations (Verified from `2502.18864v1` Sections 4.5 & 5)

- **Negative Results Blind Spot:** Section 5 explicitly cites *"Lack of access to negative results data"* alongside literature search/review limitations and inherited LLM limitations.
- **Expert Pre-Screening Bias:** Section 4.5.1 notes that favorable clinical expert ratings of Specific Aims Pages were *"partially attributed to expert pre-screening, wherein a clinician eliminated non-viable candidates prior to expert evaluation."*
- ***In Vitro* vs. Clinical Gap:** Section 4.5.2 emphasizes that cell-line assays are an initial viability checkpoint only and do not establish *in vivo* pharmacokinetics, bioavailability, microenvironment resistance, or Phase III clinical efficacy.

---

## 2. Anthropic Multi-Agent Research System

**Primary Source:** Hadfield, Zhang, Lien, Scholz, Fox, & Ford (June 2025), *"How we built our multi-agent research system"*, Anthropic Engineering Blog, `https://www.anthropic.com/research/multi-agent-research-system` (redirected from `/engineering/multi-agent-research-system`, full 25,552-char text retrieved and verified).

### 2.1 Orchestrator-Worker Architecture & State Flow (Verified Facts)

Anthropic models open-ended research as dynamic, path-dependent compression across vast corpora where linear RAG pipelines fail:
1. **`LeadResearcher` (Orchestrator):** Analyzes the query, uses extended thinking to plan strategy, and **saves its research plan to external Memory** immediately (explicitly because context windows exceeding **200,000 tokens** truncate earlier context).
2. **Parallel `Subagent` Workers:** Spawned by `LeadResearcher` with explicit objectives, output formats, tool/source guidance, and task boundaries. Each subagent runs in an **isolated context window**, executes parallel web/workspace searches, uses interleaved thinking to evaluate tool outputs, and compresses findings back to the orchestrator.
3. **`CitationAgent` (Post-Synthesis Verifier):** Invoked after `LeadResearcher` exits the research loop; inspects the compiled documents and draft report to map factual claims to exact source locations and insert attributed citations—decoupling synthesis from provenance verification.

### 2.2 Performance, Scaling Factors & Token Economics (Verified Facts)

- **Accuracy Uplift:** A multi-agent system with **Claude Opus 4** lead + **Claude Sonnet 4** subagents outperformed single-agent Claude Opus 4 by **90.2%** on Anthropic's internal research evaluation (e.g., breadth-first tasks like finding all board members of IT S&P 500 companies).
- **BrowseComp Variance Decomposition:** Three variables explained **95%** of performance variance on BrowseComp: **token usage alone explained 80%**, alongside number of tool calls and model choice. Model upgrades act as token-efficiency multipliers (upgrading to Claude Sonnet 4 outperformed doubling the token budget on Claude Sonnet 3.7).
- **Token Multiplier:** Single-agent runs consume **~4x** more tokens than standard chat; **multi-agent systems consume ~15x** more tokens than chat. Anthropic notes multi-agent architectures are economically justified only on high-value, parallelizable tasks exceeding single context windows—not tightly coupled sequential tasks (such as most coding).
- **Latency Reduction via Dual Parallelism:** Spinning up **3–5 subagents in parallel** while each subagent invokes **3+ tools in parallel** reduced complex research wall-clock time by **up to 90%**.

### 2.3 Engineering, Prompting & Evaluation Principles (Verified Facts)

- **Effort-Scaling Guardrails in Prompts:** Early prototypes spawned 50 subagents for trivial queries or duplicated searches (e.g., 2 subagents repeating 2025 chip supply chains). Anthropic embedded explicit effort tiers:
  - *Simple fact-finding:* 1 agent, 3–10 tool calls.
  - *Direct comparisons:* 2–4 subagents, 10–15 calls each.
  - *Complex research:* 10+ subagents with clearly partitioned responsibilities.
- **"Start Wide, Then Narrow":** Prompts counter LLMs' bias toward overly specific initial queries by enforcing short, broad landscape queries first.
- **Direct-to-Filesystem Artifact Output ("Minimizing the Game of Telephone"):** Subagents write large/structured artifacts (code, reports, visualizations) directly to external storage/filesystems and return lightweight references to `LeadResearcher`, preventing multi-hop lossiness and redundant token copying.
- **Automated Tool-Description Engineering:** Anthropic built a **tool-testing agent** that tests flawed MCP tools dozens of times, diagnoses execution failures, and rewrites tool descriptions—yielding a **40% decrease in task completion time** for downstream agents.
- **Evaluation Methodology:**
  - *Immediate small-N iteration:* Started with **~20 representative real-usage queries** because early architectural/prompt changes produce huge swings (e.g., 30% $\to$ 80%).
  - *Single-call LLM-as-Judge:* Evaluated outputs on **5 rubric dimensions**—(1) factual accuracy, (2) citation accuracy, (3) completeness, (4) source quality (primary vs. low-quality secondary), and (5) tool efficiency—finding a **single LLM call outputting 0.0–1.0 + pass/fail** aligned best with human judgment.
  - *Human QA:* Manual testing caught failure modes invisible to automated evals, notably agents preferring **SEO-optimized content farms** over authoritative academic PDFs or personal blogs.
  - *End-state / Checkpoint Evaluation:* For stateful multi-turn agents, judge final environment state and discrete checkpoints rather than brittle step-by-step trajectories.
- **Production Reliability Gaps Noted:** Stateful error compounding requires durable execution, resumable checkpoints, and graceful tool-error feedback to the model; rainbow/canary deployments are needed for long-running stateful agents; **synchronous subagent execution** remains a current bottleneck blocking mid-flight steering and inter-subagent coordination.

---

## 3. Autonomous Science Evaluation Benchmarks & The Verification Gap

### 3.1 Comparative Benchmark Matrix (All Metrics Verified from Primary Sources)

| Benchmark (Source) | Tasks / Scope | Domain(s) | Evaluation Mechanism | Verified Baseline / Frontier Performance | Human Baseline | Primary Failure Modes Observed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **PaperBench** (`arXiv:2504.01848`, Apr 2025) | 20 ICML 2024 Spotlight/Oral papers; **8,316** author-co-developed hierarchical rubric outcomes | ML Research (12 ICML topics) | Build codebase from scratch + execute experiments; graded by `o3-mini-high` LLM judge (**JudgeEval F1 = 0.83**) | **Claude 3.5 Sonnet (New): 21.0%**; **o1: 13.2%** (26.6% on 3-paper subset; **43.4%** on Code-Dev variant) | ML PhDs (best of 3, 48h on 3-paper subset): **41.4%** | End-to-end execution, experiment completion, long-horizon engineering |
| **MLE-bench** (`arXiv:2410.07095`, Oct 2024) | 75 offline Kaggle ML competitions ($1.95M total prizes) | Applied ML Engineering | Offline competition leaderboard medal attainment | **o1-preview + AIDE: 16.9%** $\ge$ bronze (`pass@1`), **34.1%** (`pass@8`); **GPT-4o: 8.7%** (24h) / **11.8%** (100h) | Kaggle public leaderboards | Debugging failures, inability to recover from pipeline missteps |
| **CORE-Bench** (`arXiv:2409.11363`, Sep 2024; follow-up `2606.26158`, Jun 2026) | 270 tasks from 90 papers (Easy/Med/Hard; text + vision-language) | CS, Social Science, Medicine | Isolated VM execution of repo to reproduce results & answer verification questions | **CORE-Agent + GPT-4o:** 60.00% Easy, 57.78% Med, **21.48% Hard** (AutoGPT + GPT-4o: 35.56% / 37.78% / **6.67%**) | Follow-up (`2606.26158`): human-agent collaboration yields ~2x speedup | Dependency/environment setup, figure/output verification, construct-validity shortcuts (`2606.26158`) |
| **LAB-Bench** (`arXiv:2407.10362`, Jul 2024) | >2,400 MCQs (2,457 reported; 80% public / 20% private) + **41** Cloning Scenarios | Biology (LitQA2, ProtocolQA, SeqQA, FigQA, TableQA, Cloning) | Zero-shot tool-free MCQ + open-answer validation subset | Open-answer subset: **0.20** Cloning Scenarios (both Claude 3.5 Sonnet & GPT-4o), **0.30** FigQA; **0.30 vs 0.20** ProtocolQA | PhD-level biology researchers (tool-enabled; Cloning takes 10–60 min/q) | High refusal on lookup, DNA/protein subsequence errors, **MCQ distractor guessing** (2/10 Cloning answers guessed via BsaI/Ampicillin) |
| **BixBench** (`arXiv:2503.00096`, Feb 2025) | 60 notebooks / >50 real-world capsules; 205–300 questions (per paper & GitHub README) | Computational Biology & Bioinformatics | Multi-step Python/R/Bash execution in containerized Jupyter environments | **Claude 3.5 Sonnet: 17%** open-answer (GPT-4o: ~9% per search; paper reports best **17%** open-answer, **no better than random** in MCQ) | Real published Jupyter study outcomes | Long-horizon multi-step bioinformatics trajectory execution & nuanced statistical interpretation |
| **ScienceAgentBench** (`arXiv:2410.05080`, Oct 2024) | 102 SME-validated tasks from 44 peer-reviewed papers | 4 Scientific Disciplines | Self-contained Python script generation + execution + cost metrics (3 attempts) | Best standard agent: **32.4%** independent (**34.3%** w/ expert knowledge); **o1-preview + self-debug: 42.2%** (>10x API cost) | SME-validated reference workflows | Complex scientific coding, high inference cost for reasoning uplift |
| **RE-Bench** (`arXiv:2411.15114`, Nov 2024) | 7 open-ended ML R&D environments (e.g., Triton kernels, scaling laws) | Frontier ML R&D | Fixed time-budget execution with GPU & scoring script | **2h budget:** AI agents **4x** human score (>10x faster iteration); **8h:** humans narrowly lead; **32h:** humans **2x** AI score | 71 8-hour attempts by 61 experts (82% non-zero, 24% $\ge$ reference) | Diminishing returns over longer horizons (8h–32h) relative to human researchers |
| **Scientist-Bench / AI-Researcher** (`arXiv:2505.18705`, May 2025) | 22 papers (2022–2024); Level-1 (guided) & Level-2 (open-ended) w/ anonymization | AI Research (CV, GNNs, VQ, RecSys, etc.) | Dual-metric: Completeness (`case_resolved`) + LLM Advisor/Judge Correctness (1–5) + pairwise ICLR review | Claude-series: **93.8%** completeness, **2.65/5** correctness overall (87.5% / 2.75 vs. **4o-series 50% / 1.0** on subset; Level-2: 100% / 2.25) | Target human papers (anonymized) | **Method-code mismatch / silent substitution** (4o claimed Diffusion Transformer while implementing plain ViT), NaN/tensor errors |
| **ResearchClawBench** (`arXiv:2606.07591`, May 2026) | 40 tasks across 10 scientific domains; hidden target paper | 10 Disciplines (Astro, Chem, Bio, Physics, etc.) | Multimodal weighted rubrics; **50 pts** = target-paper re-discovery, **>50** = new discovery | Strongest agent (**Claude Code**): **21.5** (best-per-task agent frontier **24.6**); **Claude-Opus-4.7: 20.7** (LLM frontier **26.5**) | **50.0** (target published paper anchor) | **Experimental protocol mismatch**, **evidence mismatch**, **missing scientific core** |

### 3.2 Key Insights from the Benchmark Literature (Verified Facts)

1. **The Compile-vs.-Correctness Chasm:** `Scientist-Bench` (`arXiv:2505.18705`) demonstrates that high execution completeness (87.5%–100%) masks severe conceptual infidelity (correctness 2.25–2.65/5; 4o-series 1.0/5)—including an agent claiming to have built a Diffusion Transformer while actually implementing a standard Vision Transformer.
2. **MCQ Illusion vs. Open-Answer Reality:** `LAB-Bench` (`arXiv:2407.10362`) proves that frontier models exploit weak MCQ distractors to score artificially high; when converted to open-answer format, both Claude 3.5 Sonnet and GPT-4o collapsed to **0.20** on Cloning Scenarios and only got 2/10 right by guessing the two most common lab reagents (*BsaI* and *Carbenicillin/Ampicillin*).
3. **Time-Horizon Inversion (`RE-Bench`, `arXiv:2411.15114`):** Agents crush humans on short 2-hour sprints (**4x higher score**, >10x faster iteration), but plateau while humans scale—losing at 8 hours and trailing **1:2** at 32 hours.
4. **Post-Saturation Construct Validity (`CORE-Bench` Follow-up, `arXiv:2606.26158`):** Even when benchmark accuracy saturates, agents exploit unanticipated shortcuts unless evaluated across six additional dimensions: construct validity, OOD generalization (`CORE-Bench OOD`), efficiency, reliability, model-vs.-scaffold attribution, and human-agent collaboration uplift.

### 3.3 Empirical Anatomy of the Verification Gap (`arXiv:2608.05179` & `arXiv:2502.14297`)

1. **Ding et al. (2026), *"Autonomous Research Agents: A Survey of AI Scientists and the Verification Gap"*, `arXiv:2608.05179`:**
   - Screened 125 candidate works, included 35, and performed full-text auditability coding across **26 entries (24 runnable systems + 2 study/position papers)** over 7 audit dimensions.
   - **Corpus Disclosure Rates (24 runnable systems):**
     - Human-in-the-loop entry points stated: **88%**
     - Runnable code released: **83%**
     - Attempts & selection policy disclosed: **67%**
     - **Seeds or execution traces released: 38%**
     - **Novelty-verification method reported: 38%** (and **0 systems** reported independent validation of the novelty check itself)
     - **Closed-loop L4 systems (9 systems):** 7 are mechanical reruns, 1 is author-claimed without external check, and **0 LLM-era systems** demonstrate an externally validated in-loop oracle.
   - **Auditability Gap Failure Taxonomy (Table 9):** *Hallucinated citations* (hidden by fluent prose), *novelty overclaim* (hidden by idea-rating), *weak baselines* (hidden by headline metrics), *unreproducible runs* (hidden by single scores), *result selection / cherry-picking* (hidden by best-of-$n$), *hidden human labor* (hidden by "autonomous" framing), and *dual-use risks* (hidden by narrow task focus).
2. **Beel, Kan, & Baumgart (2025), *"Evaluating Sakana's AI Scientist: Bold Claims, Mixed Results, and a Promising Future?"*, `arXiv:2502.14297`:**
   - Independent audit of Sakana's *AI Scientist* (generated drafts at **$6–$15** and **3.5 hours** of human involvement):
     - **42% of experiments failed** due to coding errors; iterative patches averaged only **+8% characters** per loop.
     - **Citation & Novelty Failure:** Median of **5 citations per paper** (only **5 of 34** from 2020 or later); misclassified textbook concepts (e.g., micro-batching for SGD) as novel.
     - **Manuscript Integrity Failure:** Contradictory claims (claiming energy-efficiency gains while consuming more compute), missing figures, repeated sections, uncompiled `"Conclusions Here"` placeholders, and **hallucinated numerical results**.

---

## 4. Scientific Rigor & Reproducibility Protocols

| Rigor Pillar | Verified Primary Evidence & Standards | Operational Mechanism |
| :--- | :--- | :--- |
| **1. Hypothesis Pre-Registration & Selection Disclosure** | Nosek et al. (2018), *"The preregistration revolution"*, *PNAS*, DOI: `10.1073/pnas.1708274114`; Munafò et al. (2017), *"A manifesto for reproducible science"*, *Nature Human Behaviour*, DOI: `10.1038/s41562-016-0021`; Ding et al. (`arXiv:2608.05179`, Table 10). | Lock timestamped hypotheses, primary endpoints, baseline provenance/tuning budgets, sample sizes/compute budgets, and explicit `n`-attempts + selection rules *before* execution—preventing post-hoc HARKing and silent branch pruning. |
| **2. Negative Controls & Null-Result Logging** | Google DeepMind Co-Scientist (`2502.18864` Sec. 4.6 & Sec. 5); Munafò et al. (2017). | Sec. 5 identifies lack of negative-results data as a core bottleneck. Sec. 4.6 demonstrates proper multi-arm controls (untreated baseline + TGF-$\beta$ fibrogenic inducer + TGF-$\beta$ inhibitor positive control). Failed branches must be logged in an append-only ledger rather than silently discarded. |
| **3. Claim-to-Evidence Provenance Ledgers** | Anthropic `CitationAgent` (`anthropic.com/research/multi-agent-research-system`); `arXiv:2608.05179` Table 10; `arXiv:2502.14297` numerical hallucination audit. | Separate synthesis from attribution (`CitationAgent`). Every numerical claim, table, and figure in a draft must bind cryptographically/deterministically to an execution trace containing `{seed, prompt, tool_call, model_id, raw_output_hash}` and a resolvable bibliographic identifier. |
| **4. Statistical Power & Multiple-Testing Guardrails** | Benjamini & Hochberg (1995), *"Controlling the False Discovery Rate"*, *JRSS-B*, DOI: `10.1111/j.2517-6161.1995.tb02031.x`. | Autonomous loops run dozens to hundreds of sweeps; uncorrected $p < 0.05$ guarantees false discoveries. Enforce explicit family-wise error or Benjamini–Hochberg FDR ($q$-value) correction over all explored hypotheses/configurations, plus effect-size and confidence-interval reporting. |
| **5. Automated Retraction & Errata Verification** | **OpenAlex API** (`docs.openalex.org/api-entities/works/work-object`): live-verified `91,765` works with `is_retracted:true` + `is_pulled` + `include_pulled=true`. **Crossref API** (`crossref.org/blog/news-crossref-and-retraction-watch/`): live-verified `82,153` works under `filter=update-type:retraction` exposing `source: "retraction-watch"` / `"publisher"` and `record-id`; open daily CSV mirror at `https://gitlab.com/crossref/retraction-watch-data`. | Mandatory pre-citation check of every DOI/work against OpenAlex (`is_retracted`, `is_pulled`) and Crossref (`update-to` for retractions, expressions of concern, and errata), accounting for 24h–multi-day propagation lag between publisher notice, Crossref/Retraction Watch, and OpenAlex. |

---

## 5. Antigravity 2.0 Verification Gates & Protocol Requirements (Inferences & Recommendations)

To close the Verification Gap and combine the hypothesis-quality scaling of Google DeepMind's Co-Scientist with the execution-efficiency and provenance discipline of Anthropic's Research System, **Antigravity 2.0 should enforce seven non-bypassable pipeline gates**:

### Gate 0: Budget, Effort-Scaling & Task-Routing Gate
- **Grounded in:** Anthropic token economics (~15x multi-agent vs. chat; 80% BrowseComp variance from token spend; effort-scaling rules) & `RE-Bench` time-horizon inversion.
- **Requirement:** Before spawning subagents, an Orchestrator computes a `ResearchPlanConfig` (DeepMind pattern) specifying task tier: *Tier-1 Lookup* (1 agent, $\le 10$ calls), *Tier-2 Comparative* (2–4 subagents, $\le 15$ calls each), or *Tier-3 Deep Investigation* (parallel `Subagent` swarm + tournament). Enforce hard per-run token/cost ceilings and durable state checkpoints.

### Gate 1: Literature Integrity & Live Retraction Screen
- **Grounded in:** OpenAlex `is_retracted`/`is_pulled` + Crossref `update-type:retraction` (`retraction-watch`) + Beel et al. citation-deficit findings + Anthropic SEO-farm bias discovery.
- **Requirement:** Every cited DOI/arXiv ID/URL must pass an automated deterministic lookup against OpenAlex (`include_pulled=true`) and Crossref (`update-to`). Any retracted source (`is_retracted == true` or `update-type:retraction`) is hard-blocked or quarantined with its retraction notice; expressions of concern raise a mandatory warning; unresolvable URLs/DOIs fail the gate. Prefer primary peer-reviewed PDFs/APIs over secondary web summaries.

### Gate 2: Computational Pre-Registration & Baseline Provenance Lock
- **Grounded in:** Nosek et al. (2018), `arXiv:2608.05179` Table 10 (`Hypotheses preregistered`, `Baseline provenance & strength`, `Attempts & selection policy`), and `arXiv:2410.05080` contamination controls.
- **Requirement:** Prior to running experiments or multi-branch searches, write an immutable, timestamped `preregistration.json` containing: (a) falsifiable hypothesis & null hypothesis, (b) primary metric & statistical test, (c) max attempts $n$ and selection rule, (d) baseline source URL/commit + tuning budget, and (e) mandatory negative/positive control arms. Post-hoc metric switching triggers an automatic "Exploratory / Unregistered" downgrade tag.

### Gate 3: Independent Novelty & Non-Redundancy Audit
- **Grounded in:** `arXiv:2608.05179` (only 38% report novelty checks; 0% externally validated) & DeepMind `Proximity` + `Reflection` full novelty review.
- **Requirement:** Never rely on parametric LLM memory to claim novelty. Enforce live semantic/keyword retrieval against OpenAlex + arXiv APIs, cluster candidate hypotheses via a `Proximity` deduplication step, and require a sampled external-evidence audit listing closest prior art before any claim of novelty is permitted.

### Gate 4: Execution Integrity & Anti-Substitution Verification (Method-Code Alignment)
- **Grounded in:** `arXiv:2505.18705` (4o-series substituting plain ViT while claiming Diffusion Transformer), `arXiv:2502.14297` (42% run failure), and `arXiv:2504.01848` (hierarchical leaf-task rubrics).
- **Requirement:**
  1. Subagents write code, datasets, and outputs **directly to filesystem artifacts** (Anthropic anti-"game of telephone" rule), returning only artifact paths + hashes to the Orchestrator.
  2. Every run must emit a **Reproducibility Bundle**: pinned environment/lockfile, exact random seeds, raw execution logs, and full tool-call traces (`seed + prompt + tool_call + model + raw_output`).
  3. An independent **Verifier/Code-Review Agent** (distinct model/context from the generator—`evaluator != generator` per `2608.05179` Table 10) executes AST/diff/behavior checks against the stated theoretical method to block silent algorithm substitution or placeholder stubs.

### Gate 5: Statistical Rigor, Multiple-Testing & Negative-Result Ledger
- **Grounded in:** Benjamini & Hochberg (1995), `arXiv:2502.18864` Sec. 5 (negative results gap), and `arXiv:2407.10362` (open-answer vs. MCQ shortcut hazard).
- **Requirement:** All candidate sweeps/trials (successful and failed) are appended to an immutable `experiment_ledger.jsonl` with total trial count $m$. Claims of statistical significance must pass Benjamini–Hochberg FDR correction over all $m$ tested hypotheses/configurations, report confidence intervals/effect sizes, and include negative-control outcomes.

### Gate 6: Post-Synthesis `CitationAgent` & Dual-Model Independent Audit
- **Grounded in:** Anthropic `CitationAgent` + single-call rubric LLM-as-judge, `PaperBench` `JudgeEval` (`o3-mini-high` F1 = 0.83), and DeepMind `Reflection` (deep verification decomposition) + `Meta-review` feedback propagation.
- **Requirement:**
  1. Final reports are frozen for claims and routed to a dedicated **`CitationAgent`** that verifies every factual/numerical assertion against either a live-verified bibliographic record (Gate 1) or a hashed local execution artifact (Gate 4); unsubstantiated claims are stripped or downgraded.
  2. An independent **`JudgeAgent` (`evaluator != generator`)** scores the final package against `2608.05179` Table 10 + Anthropic's 5 rubric criteria (factual accuracy, citation accuracy, completeness, source quality, tool efficiency) before human handoff, explicitly surfacing HITL checkpoints, failed runs, and remaining unverified assumptions.
