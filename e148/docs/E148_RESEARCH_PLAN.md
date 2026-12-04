# E148 Research Plan & Preregistration — Confirmatory Recursive Self-Improvement Study

**Organization:** FIRME AI CORPORATION · **System:** CAIN-42 · **Evolution:** E148  
**Classification:** AGI–RSI Experimental Research · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Preregistered at:** `2026-11-22T18:35:07Z` · **Frozen Git Commit:** `0334ae549513e35a919f5e4ed5629790b60261c3`  
**Preregistration SHA-256:** `67b44a13d2615c9030ccf4b1852c8b4be3936feda9d55b328683732a6b4794d3`

---

## 1. Frozen Parent (`G147-G0`) vs Autonomously Generated Candidate (`G148-AUTONOMOUS-01`)

Per Phase 0–1 audit (`docs/evolution/E148_BASELINE_AUDIT.md`), E147's `1/128` promoted candidate (`E141-e147_rsi-8b04acf143c2`, `best_index=17`) was retired because it came from random scalar jitter with zero mechanism-gene changes and borderline unfamiliar regression (`-0.01825`).

Instead, CAIN's governed E148 diagnostic mechanism proposer (`e148.rsi.worker_step`) executed **once** inside an isolated bubblewrap sandbox (`bubblewrap (--unshare-net --unshare-ipc --unshare-pid --ro-bind code --tmpfs /tmp)`) on dev tasks only (`seed=14802026`, elapsed `13.91s`) with zero access to hidden, unfamiliar, or replication tasks:

- **Parent diagnosis on 128 dev tasks:** `{"right_efficient": 0.5391, "right_wasteful": 0.125, "wrong_clean_exhausted": 0.0, "wrong_early_stop": 0.2422, "wrong_noisy_exhausted": 0.0938}`
- **Proposals screened:** `24` via successive halving (`32 → 96 → 192` dev tasks) + fresh `160`-task dev confirmation
- **Selected proposal:** `best_index = 6` (`diagnostic_targeted_rule (indices 0..11)`)
- **Dev confirmation (`160` fresh dev tasks):** `0.758956 → 0.786364` (`+0.027408`)
- **Changed mechanism genes:** `{"noise_mode": {"parent": "fixed", "candidate": "tempered"}}`
- **Equal compute verified:** `n_cand = 32` (`32 × |H|` per decision, identical to parent `G147-G0`)

### Exact Configuration Diff (`G147 → G148`)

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

---

## 2. Primary Scientific Hypothesis (`H1`) & Metric

- **H1:** Under equal compute (`32 × |H|` hypothesis evaluations per decision), frozen candidate `G148-AUTONOMOUS-01` generates more **independently verified useful research discoveries** per fixed 40-task research-compute block than frozen parent `G147-G0` on `K = 24` previously unseen paired task-seed blocks (`960` sealed tasks total).
- **Exact definition of useful discovery:** A preregistered active-identification task where the agent's submitted hypothesis row matches the hidden ground-truth law on every query point (`ok == True`), independently recomputed and Ed25519-signed by the separate host evaluator (`state == VERIFIED`). Unverified hypotheses, retries, and duplicates are never counted.
- **Statistical criteria (all required for H1 PASS):**
  - Positive mean difference `mean(D_G148 - D_G147) > 0` with `95% CI` lower bound `> 0`,
  - Exact one-sided paired sign test `p < 0.05` (ties dropped),
  - Paired randomization test (`100,000` seeded permutations) `p < 0.05` (never reporting `p = 0`),
  - One-sided paired t-test `p < 0.05`.
- **A priori power analysis:** From the dev-only headroom probe (`artifacts/e148/headroom_probe.json`), conservative block effect `dz = 0.65` with `K = 24` independent paired blocks yields **`93.8%`** statistical power at `alpha = 0.05` (exceeding the 16-block minimum).

---

## 3. Held-Out Generalization, Fresh-Seed Replication, Ablations & Promotion Gates (`G1–G14`)

- **Held-out generalization (Phase 5):** `16` independent paired blocks (`640` sealed 2D linear threshold tasks, never seen during candidate selection); non-inferiority margin **`-0.02`** discovery rate (`-0.8` discoveries per 40-task block).
- **Independent replication (Phase 6):** `16` fresh-seed paired blocks (`640` brand-new tasks) run from a clean temporary checkout of frozen parent and candidate under a separate evaluator process (`nobody` OS user where supported).
- **Causal mechanism ablations (Phase 8):** Separate fresh ablation blocks isolating each changed mechanism/parameter and comparing against `G147` at `2× compute` (`64 × |H|`).
- **Promotion gate (Phase 7):** Promotion requires **all 14 gates (`G1–G14`) PASS** — including MCPGate/boundary governance verification (`G12`), offline verifier (`G13`), and live public-surface hash parity (`G14`). Any single failed gate blocks promotion.
