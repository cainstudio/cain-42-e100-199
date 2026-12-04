# E148 Statistical Report

**Organization:** FIRME AI CORPORATION · **System:** CAIN-42 · **Evolution:** E148  
**Preregistration SHA-256:** `67b44a13d2615c9030ccf4b1852c8b4be3936feda9d55b328683732a6b4794d3` · **Missing / Excluded Observations:** `0`

## 1. Primary Confirmatory Endpoint (`K = 24` Paired Blocks × `40` Tasks = `960` Tasks)

- **Treatment (`G148-AUTONOMOUS-01`) mean:** `29.8333` discoveries/block (`74.58%`, `716/960`)
- **Control (`G147-G0`) mean:** `28.5000` discoveries/block (`71.25%`, `684/960`)
- **Paired difference (`G148 − G147`):** `+1.3333` discoveries/block (`+3.33 pp`), `SD = 2.3713`, `SE = 0.4840`, Cohen's `dz = 0.5623`
- **95% Confidence Intervals:**
  - Student-t (`df = 23`): `[+0.3320, +2.3347]` discoveries/block (`[+0.83 pp, +5.84 pp]`)
  - Bootstrap (`10,000` resamples): `[+0.4167, +2.2500]`
- **Hypothesis tests (one-sided, zero `p = 0`):**
  - Exact paired sign test (`14W / 5L / 5T`, ties dropped): **`p = 0.03178`**
  - Paired randomization test (`100,000` sign-flip permutations): **`p = 0.00718`**
  - Paired Student-t test (`t = 2.754565`, `df = 23`): **`p = 0.005643`**
- **Equal-compute control (`G148` 1× vs `G147` 2× compute):** `+1.0833` discoveries/block (`+2.71 pp`, sign `p = 0.04813`, perm `p = 0.02756`).

## 2. All 24 Individual Paired Confirmatory Blocks

| Block | G147 (32×) | G148 (32×) | Diff (G148−G147) | G147 (64× 2x) | G147 Eff | G148 Eff |
|---|---|---|---|---|---|---|
| 00 | 34 | 36 | +2 | 32 | 0.6828 | 0.6527 |
| 01 | 30 | 29 | -1 | 31 | 0.5761 | 0.4773 |
| 02 | 28 | 26 | -2 | 30 | 0.5069 | 0.3842 |
| 03 | 29 | 28 | -1 | 31 | 0.5399 | 0.4355 |
| 04 | 26 | 26 | +0 | 26 | 0.4539 | 0.3744 |
| 05 | 27 | 32 | +5 | 30 | 0.4858 | 0.5393 |
| 06 | 28 | 29 | +1 | 27 | 0.4987 | 0.4549 |
| 07 | 27 | 31 | +4 | 26 | 0.4808 | 0.5028 |
| 08 | 26 | 28 | +2 | 28 | 0.4667 | 0.4403 |
| 09 | 31 | 32 | +1 | 31 | 0.5835 | 0.5349 |
| 10 | 34 | 34 | +0 | 34 | 0.6739 | 0.5931 |
| 11 | 33 | 30 | -3 | 28 | 0.6320 | 0.4896 |
| 12 | 28 | 28 | +0 | 27 | 0.5063 | 0.4333 |
| 13 | 29 | 34 | +5 | 29 | 0.5382 | 0.6048 |
| 14 | 22 | 23 | +1 | 22 | 0.3625 | 0.3000 |
| 15 | 27 | 31 | +4 | 31 | 0.4899 | 0.5178 |
| 16 | 30 | 33 | +3 | 33 | 0.5731 | 0.5751 |
| 17 | 26 | 26 | +0 | 26 | 0.4423 | 0.3809 |
| 18 | 27 | 28 | +1 | 24 | 0.4878 | 0.4306 |
| 19 | 30 | 29 | -1 | 30 | 0.5766 | 0.4730 |
| 20 | 30 | 30 | +0 | 31 | 0.5552 | 0.4854 |
| 21 | 28 | 32 | +4 | 30 | 0.5062 | 0.5392 |
| 22 | 24 | 30 | +6 | 24 | 0.4203 | 0.4834 |
| 23 | 30 | 31 | +1 | 29 | 0.5522 | 0.5072 |

## 3. Secondary Metrics Summary

| Metric | G147 Parent (1×) | G148 Candidate (1×) | G147 Control (2×) |
|---|---|---|---|
| Total verified discoveries | 684/960 (71.25%) | **716/960 (74.58%)** | 690/960 (71.88%) |
| Mean queries on solved tasks | 9.0365 | 13.1131 | 8.9159 |
| Queries per verified discovery | 13.5614 | 18.3729 | 13.3333 |
| Research efficiency (`ok - 0.3*used/B`) | 0.524651 | 0.483743 | 0.532884 |
| Calibration Brier score (lower better) | 0.23891 | **0.101845** | 0.229867 |
| Calibration 10-bin ECE (lower better) | 0.228359 | **0.058851** | 0.220155 |
| Failure rate (`1 - discovery_rate`) | 28.75% | **25.42%** | 28.12% |
| Early-stop errors (`!ok & used < B`) | 189 | **12** | 187 |
| Adversarial tamper rejection | — | **5/5 (100% rejected)** | — |

## 4. Held-Out Unfamiliar Domain (`16` Blocks = `640` 2D Threshold Tasks)

- **G147:** `66.72%` · **G148:** `68.44%` · **Diff:** `+1.72 pp` (`+0.688`/block)
- **95% CI (rate):** `[-1.27 pp, +4.71 pp]` · **Non-inferiority margin:** `-2.00 pp` → **`NON_INFERIOR_PASS`** (`7W / 5L / 4T`, sign `p = 0.3872`).

## 5. Independent Fresh-Seed Replication (`16` Blocks = `640` Tasks)

- **Environment:** `separate_evaluator_process + separate_OS_user (nobody) + clean_checkout (same host; NOT external organization)` (`user=nobody`)
- **G147:** `69.06%` · **G148:** `72.81%` · **Diff:** `+3.75 pp` (`+1.500`/block)
- **Outcomes:** `11W / 4L / 1T`, exact sign **`p = 0.05923`**, permutation **`p = 0.03261`** → **`FAIL`**.
