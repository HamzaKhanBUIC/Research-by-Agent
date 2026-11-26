---
name: rba-hypothesis-tournament
description: Run Stage 2 multi-perspective hypothesis generation and blind pairwise Elo tournament ranking (DeepMind AI Co-Scientist + STORM + HypoGen Bit-Flip-Spark). Use when selecting and refining testable hypotheses for a study.
---

# RBA-Lab Stage 2: Hypothesis Generation & Elo Tournament

## Procedure
1. **Perspective Decomposition:** Read `<study_dir>/literature_brief.md` and generate 5–8 non-overlapping hypotheses from distinct mechanistic, statistical, and adversarial angles.
2. **Bit-Flip-Spark Framing:** Each hypothesis MUST declare:
   - `conventional_assumption` (what existing literature assumes)
   - `bit_flip_spark` (the assumption challenged and why)
   - `falsifiable_H1` and `null_H0`
   - `negative_control` (placebo, permutation, or matched control arm)
   - `midterm_pilot_24h` (5–10% subsample Go/No-Go check)
3. **Proximity Clustering:** Deduplicate near-identical hypotheses before tournament pairing.
4. **Pairwise Elo Tournament (init = 1200):** Dispatch blind randomized pairs `(A, B)` to a separate judge model (`tools/dispatch_worker.py --tier carbon --mode plan`) using the Role 4 prompt in `docs/05_PROMPT_LIBRARY.md`. Update Elo ratings (`K = 32`) and apply non-destructive evolution operators (`literature_grounding`, `repair_control`, `simplify`) to top candidates without overwriting originals.
5. **Lock Winner:** Write the winning hypothesis and controls into `<study_dir>/pre_registration.md` and commit to Git before running Stage 3.
