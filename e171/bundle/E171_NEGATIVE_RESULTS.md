# E171 Negative Results, Inconclusives, and Honest Limitations

**FIRME AI CORPORATION · CAIN-42 · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Non-Supported / Inconclusive / Blocked Items
- **H6 (INCONCLUSIVE):** Δ=+0.3333, Holm p=2.500e-01 — Real 2-model (claude-haiku-5-5 -> claude-sonnet-5-5): Sonnet+Mem=0.9167 vs RawHaiku=0.5833 ($0.0329)
- **H8 (INCONCLUSIVE):** Δ=+0.1881, Holm p=1.000e+00 — P4 vs P0=+0.1552, vs 2x P9=+0.1881 (p=3.15e-06), vs P10=-0.0076 (p=6.07e-01)
- **H9 (INCONCLUSIVE):** Δ=+4.4445, Holm p=1.000e+00 — Pareto frontier=['P1_eval_and_select']; P4 disc/1k=9.3056 vs P0=4.8611 vs 2x P9=2.1528
- **H12 (INCONCLUSIVE):** Δ=+0.2084, Holm p=7.959e-01 — Fresh-salt repl (3/4): P4-P0=+0.2084, P4-2xP9=+0.2769, EIG-Rand=+0.0347
- **Explore-then-Integrate Eval-Free vs Evaluate-and-Select (P2 vs P1):** Δ=-0.0051 (p=5.989e-01) — reported transparently regardless of sign.
- **Collective Specialization Marginal Role Ablation:** dynamic_allocator Δ=-0.0022 (p=5.454e-01).
- **External Scientific Review (Gate G16):** **BLOCKED / NOT COMPLETED** (0 external reviewers; 0 third-party reproductions).
- **Human Blinded Assessment (Task Quality & Scientific Judgment):** **NOT COMPLETED** (automated benchmarks only).
- **24h/48h Dedicated E171 Soak:** **NOT RUN** separately (crash-recovery SIGKILL drill passed; existing 48h multi-region soak cain-mr-03 observed read-only).
- **E169 & E170 Historical Gaps:** E169 was preregistered only and never completed sealed runs; E170 is actively running in another session and is never prematurely cited.
- **Constructed Research Environments:** Task pools and scientific-judgment audit suites are constructed by the same team; cross-model transfer tested 12 real vignettes across claude-haiku-5-5 and claude-sonnet-5-5 ($1.50 cap), not open-ended real-world SWE repositories.
