# CAIN-42 E143 — Preregistration (R1–R5): Diagnosis-Driven Governed RSI

**FIRME AI CORPORATION · CAIN-42 · committed before any E143 confirmatory data · 2026-11-22**
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · paid API budget $0.00 · no model calls · no weight updates · Pathway 2 only (agent harness parameters)

## What exists before this commit (disclosed)

- Diagnosis of E142 (`docs/evolution/E143_FAILURE_DIAGNOSIS.md`, `artifacts/e143/diagnosis/`), computed from the sealed E142 bundle only.
- Code: `cain/cain2027/unified/e143/rsi.py` (loop, improver, evaluator side) and inert `rsi143` hooks in the E141 engine (`worker.py`, `evaluator.py`, `discovery.py`).
- **Development observations on public seeds (not results, never reported as results):**
  - Pilot 1 (seed 777001, 3 generations, K = 4, 12 dev / 12 validation): no arm except one promoted anything; the integrate improver re-proposed the identical rejected candidate in every generation (validation t = −0.445 three times). This was a design defect. **Fix made because of this observation:** a candidate that fails validation is never validated again (tabu), and the validation result is fed into the improver's effect estimate as a second observation. The budget was raised to the values below.
  - Pilot 2 (seeds 777002, 777003, final parameters): development/validation trajectories only, recorded in `artifacts/e143/pilot/`. No sealed score was computed for any pilot.
- No experiment with the evaluator's secret salt has been run for E143 before this commit.

## Design (fixed now)

Training families (search, validation, sealed R1–R4): grid_nav, lights, causal_switch, physics_1d, crafting, arc_grid.
Held-out research domains (never used by training lineages): **A** = math_oracle, stack_machine; **B** = lever_chain, coop_agents.

Per experiment (fresh random 31-bit seed drawn by the engine), parameters `generations 4, K 5, n_dev 16, n_val 16, gate t ≥ 1.0; held-out: 2 generations, K 3, 8 dev / 8 validation; sealed: 16 training instances, 10 per held-out domain`:

| Arm | What it does |
|---|---|
| `integrate` (treatment) | K single-mechanism branches chosen by the improver (research memory of paired effects, UCB), integrate every positive branch into one descendant, validate the better of {integrated, best branch}, promote iff paired validation mean > 0 and t ≥ 1.0 |
| `select` | same improver, K + 1 branches, best branch validated (evaluate-and-select) |
| `random` | K + 1 random candidates (1–3 random knob changes) around the parent, same validation gate (compute-matched) |
| `integrate_nomem` | `integrate` with a no-memory (uniform) improver |
| `G0` | root configuration |
| held-out `inherited` / `fresh` | integrate lineage on domain A and on domain B from G0, improver memory inherited from the training `integrate` lineage vs empty |

Compute: the treatment never receives more episodes than any control (integration replaces the (K+1)-th branch); actual episode counts are recorded per arm and published.
The sandboxed worker never sees sealed instances; the evaluator recomputes the treatment lineage and one held-out lineage (chosen from its salt) from the seed, rejects the experiment on any mismatch, and signs the verdict.

## Confirmatory hypotheses

| ID | Treatment | Control | Sealed set | Answers |
|---|---|---|---|---|
| R1 | integrate final | G0 | training families | product improvement (successor of OW5) |
| R2 | integrate final | random final | training families | beats compute-matched random search with the same gate (OW5b) |
| R3 | integrate final | select final | training families | explore-then-integrate vs evaluate-and-select |
| R4 | integrate final | integrate_nomem final | training families | research memory helps (OW6) |
| R5 | inherited improver final | fresh improver final | held-out domains A + B | the improver improved: inherited improvement mechanism beats a fresh one on unseen domains (OW7, improver improvement) |

## Analysis plan (fixed now)

- Unit = one experiment. Experiment-level outcome = mean over that experiment's sealed instances (R5: over the 20 held-out instances, A then B). Ties dropped.
- One-sided exact sign test across experiments; **Holm–Bonferroni across R1–R5 at α = 0.05**. Effect: mean experiment-level difference, 95 % percentile bootstrap (10,000 resamples, seed 143), Cohen's d_z. Practical threshold |mean difference| ≥ 0.02; significant below it = "significant but small".
- Verdicts: SUPPORTED / SUPPORTED (significant but small) / NOT SUPPORTED / NOT SUPPORTED (treatment worse) / UNDERPOWERED (fewer than the required experiments).
- **Repeatable multi-generation RSI** is claimed only if R1, R2 **and** R5 are all SUPPORTED (product improvement over G0, over compute-matched random search, and improver improvement transferring to both held-out domains — R5 secondary check: inherited ≥ fresh in mean on A and on B separately). Otherwise RSI stays EXPERIMENTAL and the outcome is published as is. RSI stays EXPERIMENTAL in every outcome of this study regardless (constructed domains, same team).

## Stopping rule (fixed now)

Analyse at the first export after **40 verified `rsi143` experiments**, or **6 hours** after the E143 campaign start, whichever comes first. Fewer than 40 at that point → UNDERPOWERED for every R. No interim look: the publication engine shows only the count of verified experiments until the cutoff, never an interim effect. Retries count once; REJECTED experiments are excluded and counted.

## Secondary (descriptive only)

Per-generation sealed curve of the integrate lineage; promotions per arm; false promotions (validation passed, sealed lower); improver prediction error (predicted vs actual paired effect) by generation; branch hit rate by generation; integration frequency; held-out A and B separately; transfer of the trained product (integrate final vs G0 on held-out domains).

## What counts as failure

Each R fails if its Holm-adjusted test is not significant in the predicted direction. Expected risks from the diagnosis: R2 (random search with the same gate may match the improver), R4/R5 (memory over 4 generations may still be too thin). All outcomes are published, including on the three homepages.
