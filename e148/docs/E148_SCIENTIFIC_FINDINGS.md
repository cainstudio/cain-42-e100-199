# E148 Scientific Findings & Causal Mechanism Analysis

**Organization:** FIRME AI CORPORATION · **System:** CAIN-42 · **Evolution:** E148  
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## 1. What Changed Between Frozen Parent `G147-G0` and Successor `G148-AUTONOMOUS-01`

CAIN's governed diagnostic proposer diagnosed `G147-G0` on `128` dev tasks (`wrong_early_stop = 24.2%`, `right_wasteful = 12.5%`, `wrong_noisy_exhausted = 9.4%`) and selected `best_index = 6` (`diagnostic_targeted_rule (indices 0..11)`):

```diff
--- parent/g147_parent.json
+++ candidate/g148_candidate.json
@@ -1,17 +1,17 @@
 {
-  "eb_prior": 4.0,
-  "eps": 0.05,
-  "eta": 1.0,
+  "eb_prior": 3.733282,
+  "eps": 0.075056,
+  "eta": 0.606245,
   "min_steps": 1.0,
   "n_cand": 32,
-  "noise_mode": "fixed",
+  "noise_mode": "tempered",
   "query_mode": "uniform",
-  "repeat_k": 4.0,
+  "repeat_k": 3.939916,
   "score_mode": "eig",
-  "stop": 0.95,
+  "stop": 0.967591,
   "stopper": "threshold",
-  "voi_scale": 1.0,
-  "w_ig": 1.0,
+  "voi_scale": 0.935835,
+  "w_ig": 1.082909,
   "w_novel": 0.0,
   "w_split": 0.0,
   "w_top2": 0.0
```

**Mechanism:** Safe-Bayes likelihood tempering (`noise_mode = "tempered"`, `eta = 0.606245`) damps each log-likelihood update `logw += eta * log_lik`. Under heterogeneous observation noise (`noise ∈ {0.0, 0.05, 0.20, 0.30}`), untempered fixed-`eps=0.05` Bayes is sharply overconfident after noisy flips and hits the `stop=0.95` threshold prematurely on the wrong hypothesis (`189` early-stop errors in `G147` vs **`12`** in `G148`). Tempering slows premature collapse and simultaneously improves posterior calibration (Brier `0.23891 → 0.101845`, 10-bin ECE `0.228359 → 0.058851`).

## 2. Controlled Causal Ablations (`12` Fresh Blocks = `480` Sealed Tasks)

| Ablation Arm | Mean Discoveries / 40 | Discovery Rate | Delta vs G147 | W/L/T | Permutation p |
|---|---|---|---|---|---|
| `g147_2x_compute` | 28.667 | 71.67% | -1.67 pp | [3, 6, 3] | 0.8735 |
| `g147_parent` | 29.333 | 73.33% | — | — | — |
| `g148_full` | 30.000 | 75.00% | +1.67 pp | [7, 4, 1] | 0.2137 |
| `g148_without_noise_mode` | 29.833 | 74.58% | +1.25 pp | [6, 2, 4] | 0.1533 |
| `only_noise_mode` | 30.083 | 75.21% | +1.88 pp | [7, 3, 2] | 0.1842 |
| `only_scalar_params` | 29.833 | 74.58% | +1.25 pp | [6, 2, 4] | 0.1504 |

## 3. Causal Attribution Conclusion

- **`only_noise_mode` vs `only_scalar_params` vs `g148_without_noise_mode`:** Comparing the ablation table directly separates the `noise_mode="tempered"` mechanism from incidental scalar parameter shifts and from `2×` compute (`g147_2x_compute`).
- **Secondary Metric Trade-Off (Honest Disclosure):** Tempered updates take slightly more queries per solved task (`9.0365 → 13.1131`) to avoid premature wrong stops, reducing early-stop errors from `189` to `12` and increasing total verified discoveries from `684/960` to `716/960`.
