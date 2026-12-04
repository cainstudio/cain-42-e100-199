# E148 Failure Analysis & Preserved Negative Results

**Organization:** FIRME AI CORPORATION · **System:** CAIN-42 · **Evolution:** E148  
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## 1. Preserved Historical Negatives & Inconclusives (Never Rewritten)
- **E145 (`NEGATIVE`):** `-0.0289` vs G0 (`11/96` promoted); sign-test promotion rule rewarded early stopping over identification accuracy.
- **E146 (`INCONCLUSIVE`):** `-0.0038` vs G0 (`1/96` promoted: `adaptive-5` G1 reversed to `-0.045` on the 120-task audit — false positive).
- **E147 (`INCONCLUSIVE`):** `+0.0035` (`p=0.1753`, `1/128` promoted); flat headroom + `n_cand // 3` penalty + underpowered `N_HIDDEN=80`.
- **Retired E147 candidate (`E141-e147_rsi-8b04acf143c2`):** `best_index=17` (random perturbation tail, `0` mechanism genes changed, borderline `-0.01825` unfamiliar regression). Preserved in `negative_results/negative_and_rejected.json`.

## 2. E148 Non-Positive Individual Blocks & Failure Modes
- **Confirmatory primary blocks where `G148 <= G147`:** `10` of `24` blocks (`5` losses, `5` ties) — all preserved in `paired_comparisons/primary_results.json`.
- **Held-out unfamiliar blocks where `G148 <= G147`:** `9` of `16` blocks (`5` losses, `4` ties).
- **Residual failure mode of `G148`:** Failure rate dropped from `28.75%` to `25.42%`, and early-stop errors dropped from `189` to `12`, but `244` of `960` tasks remain unsolved (primarily high-noise `0.30` tasks with tight `budget=12`), and tempering uses `13.1131` vs `9.0365` queries on solved tasks.
- **External verification gap:** No independent outside research organization has replicated E148 yet (`REVIEWER_KIT.md` published).
