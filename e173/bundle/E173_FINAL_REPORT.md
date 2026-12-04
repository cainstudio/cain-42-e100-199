# E173 — Does CAIN-42's self-selected solving process beat its original process on REAL benchmarks?

FIRME AI CORPORATION · CAIN-42 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Real public data: **MATH** (Hendrycks et al. 2021, competition mathematics, Level 5 — the hardest level) and **HumanEval** (OpenAI, Chen et al. 2021, 164 Python programming problems scored by their official hidden tests).
Model claude-haiku-5-5; at most 2 model calls per problem for every process; 2119 model calls, $0.74 of a $2.50 ceiling. Frozen commit `bfcaea11c`.

## What the organism selected (on development problems only)

- **MATH:** original `{"style": "direct", "tool": "none", "second": "none"}` → self-selected `{"second": "verify", "style": "cot", "tool": "none"}`
  - dev {"second": "none", "style": "direct", "tool": "none"}: accuracy 0.525, 1.00 calls/problem
  - dev {"second": "none", "style": "direct", "tool": "python"}: accuracy 0.750, 1.00 calls/problem
  - dev {"second": "none", "style": "cot", "tool": "none"}: accuracy 0.925, 1.00 calls/problem
  - dev {"second": "verify", "style": "direct", "tool": "none"}: accuracy 0.900, 2.00 calls/problem
  - dev {"second": "verify", "style": "direct", "tool": "python"}: accuracy 0.875, 2.00 calls/problem
  - dev {"second": "verify", "style": "cot", "tool": "none"}: accuracy 0.950, 2.00 calls/problem
  - dev {"second": "crosscheck", "style": "direct", "tool": "none"}: accuracy 0.775, 2.00 calls/problem
  - dev {"second": "crosscheck", "style": "direct", "tool": "python"}: accuracy 0.850, 2.00 calls/problem
  - dev {"second": "crosscheck", "style": "cot", "tool": "none"}: accuracy 0.850, 2.00 calls/problem
- **HumanEval:** original `{"plan": "direct", "second": "none"}` → self-selected `{"plan": "plan_first", "second": "none"}`
  - dev {"plan": "direct", "second": "none"}: accuracy 0.975, 1.00 calls/problem
  - dev {"plan": "direct", "second": "self_review"}: accuracy 0.975, 2.00 calls/problem
  - dev {"plan": "direct", "second": "doctest_repair"}: accuracy 0.975, 1.02 calls/problem
  - dev {"plan": "plan_first", "second": "none"}: accuracy 1.000, 1.00 calls/problem
  - dev {"plan": "plan_first", "second": "self_review"}: accuracy 1.000, 2.00 calls/problem
  - dev {"plan": "plan_first", "second": "doctest_repair"}: accuracy 1.000, 1.02 calls/problem

## Confirmatory results (sealed problems never used in the selection)

- **H1 — MATH Level 5, 200 sealed problems, self-selected vs original:** 0.865 vs 0.570, difference +0.2950 (95% CI +0.2316..+0.3584; n=200; p=4e-17; won 59 / lost 0, exact McNemar p=1.7e-18) → **SUPPORTED**
- **H2 — HumanEval, 84 sealed problems, self-selected vs original:** 1.000 vs 1.000, difference +0.0000 (95% CI +0.0000..+0.0000; n=84; p=1; won 0 / lost 0, exact McNemar p=1) → **NOT_SUPPORTED**
- **H3 — self-selected vs a random process:** MATH 0.865 vs 0.865, difference +0.0000 (95% CI +0.0000..+0.0000; n=200; p=1; won 0 / lost 0, exact McNemar p=1) → **NOT_SUPPORTED**; HumanEval 1.000 vs 1.000, difference +0.0000 (95% CI +0.0000..+0.0000; n=84; p=1; won 0 / lost 0, exact McNemar p=1) → **NOT_SUPPORTED**
- **H4 — replication on a second held-out set:** MATH (100) 0.880 vs 0.650, difference +0.2300 (95% CI +0.1425..+0.3175; n=100; p=6.5e-07; won 24 / lost 1, exact McNemar p=7.7e-07) → **SUPPORTED**; HumanEval (40) 0.975 vs 1.000, difference -0.0250 (95% CI -0.0740..+0.0240; n=40; p=0.84; won 0 / lost 1, exact McNemar p=1) → **NOT_SUPPORTED**
- **H5 — AIME 2024/2025 (60 real olympiad-qualifying problems), self-selected vs original:** 0.633 vs 0.150, difference +0.4833 (95% CI +0.3558..+0.6108; n=60; p=2.5e-10; won 29 / lost 0, exact McNemar p=1.9e-09) → **SUPPORTED**
- **H6 — APPS competition level (60 problems, every hidden test must pass):** 0.650 vs 0.683, difference -0.0333 (95% CI -0.0987..+0.0320; n=60; p=0.84; won 1 / lost 3, exact McNemar p=0.94) → **NOT_SUPPORTED**
- **H7 — HumanEvalFix (164 real bug repairs, official tests):** 1.000 vs 1.000, difference +0.0000 (95% CI +0.0000..+0.0000; n=164; p=1; won 0 / lost 0, exact McNemar p=1) → **NOT_SUPPORTED**
- The random-control process drawn for MATH happened to equal the selected process (seed 173), so H3_math compares identical processes; HumanEval is saturated (100% for every process on sealed), so H2 cannot discriminate.
- Mean model calls per sealed problem: math:theta0 1.0, math:theta_star 2.0, math:theta_random 2.0, code:theta0 1.0, code:theta_star 1.0, code:theta_random 1.036

## What this does and does not show

- The problems are real and externally defined; the scorers are the benchmark's own answers and HumanEval's official hidden tests. The organism selected its process on development problems only; the sealed and replication problems were never used in the selection.
- The organism selects among designed solving strategies (reason step by step, compute with a sandboxed program, verify, cross-check, test-and-repair); it does not invent new strategies, and no model weights change.
- The gain may come partly from allowing a second model call; the original process uses one. Every process is capped at two.
- MATH and HumanEval are public and may be in the model's training data; this inflates absolute accuracy for every process equally. These are not SWE-bench or ARC results, and are not leaderboard submissions.
- One model, one run, one host; same team; no external review. AGI NOT ESTABLISHED · RSI EXPERIMENTAL.
