# E148 Phase 0 — Live Forensic Baseline Audit

**Organization:** FIRME AI CORPORATION · **System:** CAIN-42 · **Evolution:** E148  
**Classification:** AGI–RSI Experimental Research · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Audited at:** `2026-11-22T18:25:26Z` · **Git HEAD:** `0334ae549513e35a919f5e4ed5629790b60261c3`

---

## 1. Historical Evidence Integrity (Preserved Untouched)

All historical E145–E147 bundles were re-verified offline with `python3 -I` (zero CAIN imports):

| Evolution | Merkle Root | Offline Verifier | Outcome |
|---|---|---|---|
| **E145** | `3a99e8fcc9983b2f…` | `17/17 checks passed` (exit 0) | `2,188/2,188` units; RSI **NEGATIVE** (`-0.0289`, `11/96` promoted) |
| **E146** | `d2762747153e1762…` | `19/19 checks passed` (exit 0) | `408/408` units; H1 **INCONCLUSIVE** (`-0.0038`, `1/96` false positive) |
| **E147** | `04c897be86d428c9…` | `19/19 checks passed` (exit 0) | `144/144` units; H1 **INCONCLUSIVE** (`+0.0035`, `p=0.1753`, `1/128` promoted) |

**Separate program-library track (not source-parent of E145–E147):**
- **E135:** `POSITIVE_BOUNDED_RSI`, `20/20` gates, `1,548/1,548` checks, main curve `11 → 35/48` (self-written integer-DSL macro library).
- **E136:** `PARTIAL_RUN`, `14/20` gates, `780/780` checks — tier-12 unit `10/10`, campaign `0/6` (combinatorial join cost & int64 overflow ceiling).

---

## 2. Forensic Analysis of E145–E147 Failures

### E145 Sign-Test Failure (`artifacts/e145/verification/rsi_diagnosis.json`)
- G0 baseline achieved `84.2%` identification using `73.8%` of budget (`mean 0.6202`).
- E145 promoted `11/96` candidates using a per-task sign test, which rewarded candidates that stopped `1–2` queries earlier (`57–67%` budget) on easy tasks while dropping identification accuracy to `70–77%` — net **harm (`-0.0289`)**.

### E146 Safety Filter & False-Positive Audit (`E141-e146_rsi-1c895dda5715`)
- E146 replaced the sign test with a mean-based paired t-test (`N_HIDDEN=80, alpha=0.05`) + identification non-inferiority (`-0.02`) + unfamiliar non-inferiority (`-0.02`).
- Harm stopped: `11/12` branches stayed at G0. The single promotion (`adaptive-5` G1: `+0.070` on 80 hidden tasks) reversed to **`-0.045`** on the 120-task audit (`ident 0.792 vs 0.850`, `unfamiliar -0.055`), confirming it was a false positive (expected ~5 at `alpha=0.05` across 96 tests).

### E147 Three-Arm Breakdown & Forensic Inspection of the `1/128` Promoted Candidate
| Arm | Attempts | Dev Improved | Hidden t-test Pass | Ident Non-Inferior | Unfamiliar Non-Inferior | Promoted |
|---|---|---|---|---|---|---|
| `diagnostic` | 64 | 19 | 1 | 59 | 57 | **1** |
| `paramonly` | 32 | 20 | 0 | 26 | 23 | **0** |
| `randomgenes` | 32 | 18 | 0 | 23 | 25 | **0** |

**Exact identity of the `1/128` E147 promoted candidate:**
- **Experiment ID:** `E141-e147_rsi-8b04acf143c2` (`branch=diagnostic-2`, `generation=2`, `seed=1795924494`)
- **Final Audit ID:** `E141-e147_rsi-970b3006c4aa`
- **Actual generation origin (`best_index`):** **`17`** — inside the **random perturbation tail (`12..23`)**, NOT the diagnostic-targeted rules (`0..11`).
- **Actual parameter/gene diff vs G0:**
  - Mechanism genes changed: **NONE** (`noise="fixed"`, `stopper="threshold"`, `repeat=0`, `n_cand=32`).
  - Scalar weights changed: `w_ig: 1.0 → 1.312263`, `w_split: 0.0 → 0.605035`, `eps: 0.05 → 0.039694`, `stop: 0.95 → 0.915511` (`voi_scale: 1.0 → 0.491953`, unused under threshold stopper).
- **What actually moved in the 120-task E147 audit:**
  - Overall hidden score: `0.60208` vs `0.57375` (`+0.02833`, `t=1.388`, `p=0.0838` — not individually significant).
  - Verified solved tasks: `97/120` vs `95/120` (`+2` tasks: `4` won, `2` lost). `34` of `38` per-task wins came from saving ~0.3 queries via lower `stop=0.9155`.
  - Unfamiliar 2D threshold domain: **`-0.01975`** (40 tasks) and **`-0.01825`** (120 tasks, `78/120` vs `81/120` solved) — sitting within `0.00175` of failing the `-0.02` non-inferiority margin.
- **Leakage check:** PASS (bubblewrap worker `--tmpfs eval`; salted hidden/audit sets invisible to worker).

---

## 3. Phase 1 Scientific Conclusion (Why E147 `diagnostic-2` Is NOT Reused)

Although `E141-e147_rsi-8b04acf143c2` was genuinely produced by CAIN without leakage, forensic inspection shows it is **not** a strong scientific RSI candidate:
1. It came from random scalar jitter (`best_index=17`) with **zero** mechanism-gene changes.
2. Its E147 gain came primarily from stopping slightly earlier (`stop 0.95 → 0.9155`), repeating the E145 efficiency-vs-accuracy trade-off rather than clearly increasing verified discoveries (`97/120` vs `95/120`).
3. It already showed borderline regression (`-0.01825`, `-3` solved tasks) on the unfamiliar 2D threshold domain.
4. E147's `noise="mixture"` gene failed because E147 penalized it with `n_cand // 3 = 10` candidates instead of using O(1) online estimation.

Therefore, per Phase 1 protocol, E148 **retires E147 `diagnostic-2` as a rejected/insufficient candidate** (preserved in `negative_results/`) and has **CAIN's governed E148 diagnostic mechanism proposer autonomously generate ONE new candidate `G148`** from frozen parent `G147` (`G0`) on dev tasks only, then freezes and tests `G148` vs `G147` in a blinded, matched-compute, preregistered confirmatory study.

---

## 4. Live Public Deployment Audit

- **All 13 live URLs HTTP 200:** `True`
- **Three-site `/e147-snapshot.json` SHA-256 identical:** `True`
- **ClawX & Studio E147 `MANIFEST.json` identical:** `True`
- Detailed hashes saved in `artifacts/e148/public_deployment_audit.json`.
