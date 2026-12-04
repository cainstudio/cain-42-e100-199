# CAIN-42 E143 — Diagnosis of the E142 Failures (OW3, OW5, OW5b, OW6, OW7)

**FIRME AI CORPORATION · CAIN-42 · E143 Phase 2 · 2026-11-22**
Diagnostic, not confirmatory. No E142 verdict is changed. Source: the sealed bundle `artifacts/e142` (Merkle `58b9bff0…`), read-only.
Reproduce: `python3 scripts/evolution143/diagnose_e142.py` → `artifacts/e143/diagnosis/E142_FAILURE_DIAGNOSIS.json`.

## Summary

| Test | E142 outcome | Power at the observed n (Holm worst case α/9) | Experiments for 80 % power | Diagnosis |
|---|---|---|---|---|
| OW5 lineage vs G0 | 11/2/7, +0.032, not Holm-significant | **0.30** | ≈ 40 | **Underpowered.** Direction and size (above the 0.02 practical threshold) are consistent with a real but small gain. |
| OW5b lineage vs random search | 9/7/4, −0.002 | 0.008 | > 1,000 | **No real difference to detect.** Both arms are "best of 13 evaluations on 6 noisy instances"; the selection signal is mostly noise (below). |
| OW6 memory vs none | 9/7/4, +0.004 | 0.008 | > 1,000 | Memory learned from single noisy evaluations, so it stored noise. |
| OW7 inherited vs reset proposer | 2/3/15, −0.008 | 0.0 | not reachable | **Structural ties: 75 % of experiments produced the identical final configuration.** The proposer's inherited state (σ, number of knobs) barely changed what was proposed. As designed, OW7 could not succeed. |
| OW3 gated vs scratch (5 % budget) | 26/19/32, +0.007 | 0.04 | ≈ 850 | The evidence gate correctly rejected most priors, so 31–59 % of experiments (by transfer type) were **identical to scratch**. Gated transfer is safe (OW3b), but at this budget its upside is too small to detect. |

## 1. Selection noise (OW5, OW5b, OW6)

- Instance-level SD of the sealed score: **0.273**. With E142's 6 development instances the SE of a development mean is **0.111** — about **2.4×** the mean development gain of an accepted step (0.047).
- Across 28 accepted generations of the treatment lineage, development gain and sealed gain correlate only **r = 0.24**; the sealed gain is **0.48×** the development gain (winner's curse), and **9 of 27** accepted steps *lowered* the sealed score.
- Instance noise is 57–110 % of the between-experiment variance of the paired difference.
- Consequence: any proposer that keeps "the best of 13 noisy evaluations" behaves like random search. That is exactly what OW5b measured.

## 2. Structural ties (OW7, OW3)

- OW7: inheriting the proposer only differs from resetting it when the proposer's σ or n_knobs drifted *and* the drifted child was the one accepted. In 15/20 experiments the two arms ended on the same configuration.
- OW3: when the gate rejects a prior, "gated" degenerates to "scratch" exactly. A sign test discards ties, so the effective sample shrinks to 45 of 77.

## 3. Mechanisms that did move sealed scores (descriptive, from accepted steps)

Changing `change_detect` (+0.043, n = 8), the exploration `mix` (+0.032, n = 9), `rule_threshold` (+0.018, n = 7) and `planner_depth` (+0.075, n = 1) tended to help; `reset_patience` (−0.049, n = 2) and `goal_bias` (−0.048, n = 1) hurt. These are small-n observations, used only to motivate the E143 design, never as results.

## 4. Design changes for E143 (each answers one cause)

| Cause | E143 change |
|---|---|
| 6-instance selection set | 12 development instances for search **and** a separate 12-instance validation set; a child is promoted only if its paired validation gain is positive with t ≥ 1.0 |
| Random search = lineage | the random control gets the **same episode budget and the same validation gate**, so the contrast isolates the proposal mechanism |
| Proposer inheritance changed nothing | the improver is a **research memory of paired effect sizes** (what was tried, why, predicted vs actual effect, mechanism, context, reuse decision) that decides which mechanisms to try; inheriting it changes proposals by construction |
| Evaluate-and-select only | **explore-then-integrate**: K single-mechanism branches, every branch with a positive paired gain is integrated into one descendant, and the better of {integrated, best branch} goes to validation |
| No improver-improvement test | the trained improver is carried to **two held-out research domains** (families never used in training) and compared with a fresh improver at the same budget |
| n = 20 | n = 40 experiments preregistered from the power analysis |

## 5. What this diagnosis does not show

It does not show that E142's loop "really worked". OW5 may be a real small gain or noise; OW5b/OW6/OW7 had nothing detectable. The E143 confirmatory study decides, and its result is published whichever way it falls.
