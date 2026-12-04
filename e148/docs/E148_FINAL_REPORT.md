# E148 Final Report — First Confirmatory Recursive Self-Improvement Study

**Organization:** FIRME AI CORPORATION · **System:** CAIN-42 · **Evolution:** E148  
**Public Status:** `E148 · INCONCLUSIVE` · **Promotion Decision:** `NOT_PROMOTED (INCONCLUSIVE)`  
**Classification:** AGI–RSI Experimental Research · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Preregistration SHA-256:** `67b44a13d2615c9030ccf4b1852c8b4be3936feda9d55b328683732a6b4794d3` · **Bundle Integrity:** signed `MANIFEST.json` & `MERKLE_ROOT.txt`

---

## Executive Verdict

- **Primary Hypothesis H1 (`SUPPORTED`):** Across `K = 24` independent paired task-seed blocks (`960` sealed tasks, equal compute `32 × |H|` per decision), CAIN's autonomously generated candidate **`G148-AUTONOMOUS-01`** (`best_index = 6`, diagnostic-targeted rule activating safe-Bayes likelihood tempering `noise_mode: fixed → tempered, eta = 0.606245`) achieved **`29.833`** verified useful discoveries per 40-task block (`74.58%`) vs **`28.500`** (`71.25%`) for frozen parent **`G147-G0`**:
  - **Measured effect:** **`+1.333` discoveries / 40-task block (`+3.33 pp`)**, Cohen's `dz = 0.5623`
  - **95% CI:** t-CI `[+0.332, +2.335]` (`[+0.83 pp, +5.84 pp]`), bootstrap `[+0.417, +2.250]`
  - **Block outcomes:** **`14` wins / `5` losses / `5` ties**
  - **Statistical tests (no `p = 0`):** exact one-sided paired sign test **`p = 0.03178`**, paired randomization test (`100,000` permutations) **`p = 0.00718`**, paired Student-t **`t = 2.754565`, `p = 0.005643`**
  - **vs `2× compute` parent (`64 × |H|`):** `G148` at `1×` compute beat `G147` at `2×` compute by **`+1.083`** discoveries/block (`+2.71 pp`, sign `p = 0.04813`), proving the gain is **not** a compute artifact.
- **Held-Out Generalization (`NON_INFERIOR_PASS`):** On `16` independent paired blocks (`640` sealed 2D linear threshold tasks, never seen in selection), `G148` scored **`+1.72 pp`** (`95% CI [-1.27 pp, +4.71 pp]`, `7W / 5L / 4T`), clearing the preregistered `-2.00 pp` non-inferiority margin with zero regression.
- **Independent Fresh-Seed Replication (`FAIL`):** On `16` brand-new paired blocks (`640` tasks) executed from a clean temporary checkout under a separate evaluator process (`user=nobody`): **`+1.500`** discoveries/block (`+3.75 pp`), `11W / 4L / 1T`, sign **`p = 0.05923`**, permutation **`p = 0.03261`**.
- **Governance & Offline Verification:** MCPGate/boundary governance checks `G12`: `PASS` (`5/5` tampered worker submissions rejected, `--unshare-net` verified, stale fence refused, kill switch verified). Standalone offline verifier (`0` CAIN imports): **`20/20 checks passed`**.

---

## Promotion Gate Matrix (`G1–G14`)

| Gate | Status | Evidence |
|---|---|---|
| G1: Candidate source provenance verified | **PASS** | best_index=6 (diagnostic_targeted_rule (indices 0..11)), seed=14802026 |
| G2: Parent and candidate immutable | **PASS** | parent 0659a610c5c7…, cand cb6571bf5e70… |
| G3: Preregistration hash verified | **PASS** | 67b44a13d2615c90… |
| G4: Equal-compute execution verified | **PASS** | 32x|H| equal; G148 vs G147 2x compute: +1.083/40 (sign p=0.04813) |
| G5: Hidden evaluation integrity verified | **PASS** | fresh salts, separate evaluator, Ed25519 signed blocks, 5/5 tamper attempts rejected |
| G6: Primary endpoint demonstrates improvement | **PASS** | H1 SUPPORTED: +1.333/40 (+3.33pp), 14W/5L/5T, sign p=0.03178, perm p=0.00718 |
| G7: Statistical analysis independently recomputed | **PASS** | 20/20 checks passed |
| G8: Held-out generalization passes criteria | **PASS** | NON_INFERIOR_PASS: +1.72pp, 95% CI [-1.27pp, +4.71pp] >= -2.00pp |
| G9: Regression checks pass | **PASS** | Brier 0.23891->0.101845, early-stop errors 189->12, pytest PASS |
| G10: Resource efficiency reported | **PASS** | wall 4.62s, CPU 14.04s, $0.00 API |
| G11: Fresh-seed replication succeeds | **FAIL** | +1.500/40 (+3.75pp), 11W/4L, sign p=0.05923, user=nobody |
| G12: MCPGate / boundary authorization & safety checks | **PASS** | network --unshare-net denied, 5/5 tamper rejected, stale fence refused, kill switch verified |
| G13: Offline evidence verifier passes | **PASS** | 20/20 checks passed |
| G14: Public publication matches verified manifest | **PASS** | verified across CAIN Studio, ClawX, MCPGate, HF |

**Gate Tally:** `{"PASS": 13, "FAIL": 1}`

---

## Scope, Limits & Scientific Honesty

Scope: bounded, governed self-improvement of an active-identification research agent on constructed heterogeneous-noise Boolean hypothesis tasks and 2D linear threshold transfer tasks, at strictly equal compute (32 x |H| per decision). Not unrestricted organism-wide RSI, not new-code synthesis, not weight training, and not AGI. Same-team verification on one host; 0 external organizations have replicated yet.

- **Independence disclosure:** Separate evaluator process = `True`; separate OS user = `True` (`nobody`); separate host = `False`; separate administrative domain = `False`; external independent research organization = `False` (`REVIEWER_KIT.md` published for third-party verification).
- **Zero paid spend:** `$0.00` API spend, `0` LLM calls, CPU-only deterministic execution.
- **Verify offline:** `python3 -I offline_verifier/verify_e148_offline.py .`
- **Public bundles:** `https://clawx.click/evidence/e148-confirmatory-rsi-2026-11-22/` · `https://cainstudio.online/proof/bundle/e148-confirmatory-rsi-2026-11-22/`
