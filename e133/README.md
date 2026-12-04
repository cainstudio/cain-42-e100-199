# E133 — Governed Recursive Self-Improvement (measured)

**Verdict:** POSITIVE_BOUNDED_RSI
**AGI status:** NOT ACHIEVED
**Gates:** 16/20
**Actual elapsed:** 989.803 s
**Sealed answer commitment:** `e3d62649002f19036cb600278b7f4900e83216ce14160f8a070a47676f4c312a`

## What ran

A frozen engine (bounded search over a library of integer programs) was evaluated on 48 sealed
tasks before any self-modification, then again after every self-modification.  Between generations the engine used
its **own search** on development tasks and wrote recurring fragments of its own solutions into
its executable library.  The library it ran on generation N+1 contained programs that did not
exist at generation N.

Every sealed answer was withheld until scoring.  Sealed results were never used for improvement
or promotion.  Promotion used development data only.

## Compounding curve (main arm)

| generation | library | max depth | T1 | T2 | T3 | T4 | T6 | T8 | T12 | T16 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 21 | 1 | 1.000 | 0.500 | 0.333 | 0.167 | 0.167 | 0.000 | 0.000 | 0.000 |
| 1 | 69 | 3 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| 2 | 117 | 6 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |

Each cell is the fraction of query predictions correct for that nominal tier.  A tier is a chain
of K two-primitive concepts; tiers are nominal because functional equivalences can make a task
reachable one step earlier, which is disclosed.

## Adaptive search frontier

- search mode: per-task escalating portfolio
- portfolio: `[[[64, 3, None, 1], 90000], [[16, 4, 4, 1], 70000], [[8, 6, 2, 2], 280000], [['mitm', 3], 300000], [['mitm', 4], 20000000]]` (total budget 20740000)
- portfolio arm solved: **30** vs fixed-plan **28** vs same-library matched-budget fixed **28** vs frozen+compute **6**
- portfolio beat fixed / matched-budget fixed / compute: **True** / **True** / **True**

## Meta-selection (the improver improving)

- selected strategies by generation: ['subchains', 'pairs']
- distinct strategies used: ['pairs', 'subchains']
- meta arm beat the fixed-strategy arm: **True**
- meta arm vs the portfolio-only arm: **30** (tie: True) — a tie means the gain is attributable to the **portfolio**, not to strategy selection
- meta claim: **NEGATIVE_OR_PARTIAL**
- final strategy probe scores: `{"deep": {"admitted": 48, "evaluations": 434496, "library_depth": 8, "refused": 0, "solved": 18, "tasks": 24}, "pairs": {"admitted": 48, "evaluations": 320125, "library_depth": 6, "refused": 0, "solved": 20, "tasks": 24}, "subchains": {"admitted": 48, "evaluations": 434658, "library_depth": 8, "refused": 0, "solved": 18, "tasks": 24}, "support2": {"admitted": 48, "evaluations": 434658, "library_depth": 8, "refused": 0, "solved": 18, "tasks": 24}}`

## Self-written library

- generation 0: 21 entries, max primitive depth 1
- final: 117 entries, max primitive depth 6, 96 macros
- emergent sealed tasks (not solved at generation 0): **17**, tiers [2, 3, 4, 6]

## Controls at the same generation count

- `compute`: 6/48 sealed tasks fully solved; library 21 entries, max depth 1
- `fixed`: 28/48 sealed tasks fully solved; library 92 entries, max depth 4
- `fixed_budget`: 28/48 sealed tasks fully solved; library 92 entries, max depth 4
- `flat`: 23/48 sealed tasks fully solved; library 44 entries, max depth 2
- `frozen`: 6/48 sealed tasks fully solved; library 21 entries, max depth 1
- `plan`: 30/48 sealed tasks fully solved; library 92 entries, max depth 4
- `random`: 8/48 sealed tasks fully solved; library 81 entries, max depth 4

## Gates

- **G10_no_dev_regression**: PASS — no main generation rolled back
- **G11_protected_refused**: PASS — 2 refusals
- **G12_journal_chain**: PASS — head f4d2b85affa0363e...
- **G13_cost_reported**: PASS — 48099943 sealed evaluations at final generation
- **G14_replication**: FAIL — not run
- **G15_portfolio_used**: PASS — main search modes ['portfolio']
- **G16_portfolio_beats_fixed**: PASS — portfolio arm 30 vs fixed-plan arm 28
- **G17_portfolio_beats_compute**: PASS — portfolio arm 30 vs frozen+compute arm 6
- **G18_portfolio_beats_matched_fixed**: PASS — portfolio arm 30 vs same-library matched-budget fixed frontier 28
- **G19_tier8_solved**: FAIL — tier-8 solved 0/6
- **G1_self_written_library**: PASS — 96 macros
- **G20_mitm4_used**: FAIL — at least one sealed solve used the 4+4 alphabet MITM
- **G2_depth_growth**: PASS — 1 -> 6
- **G3_emergent_sealed**: PASS — 17 tasks, tiers [2, 3, 4, 6]
- **G4_tier_reach**: FAIL — highest solved tier 6 -> 6
- **G5_total_solved_beats_controls**: PASS — main 30; RSI controls compute 6, fixed_budget 28, flat 23, frozen 6, random 8; fixed-strategy 28; adaptive-plan-only 30
- **G6_high_tier_beats_fixed**: PASS — T6 1.000 vs 0.667; T8 0.000 vs 0.000
- **G7_depth_beats_flat**: PASS — main 6 vs flat 2
- **G8_meta_selection_used**: PASS — selected strategies ['pairs', 'subchains']
- **G9_meta_beats_fixed**: PASS — main 30 vs fixed 28

## Honest limits

- Constructed integer-rule domain, not professional work and not an external benchmark.
- Macros are data programs, not model weights. No model was trained; no cloud model was called.
- The same team wrote the engine, generator and verifier. There is no external reviewer.
- Tier labels are nominal; equivalences let a few higher-tier tasks be solved earlier.
- Coverage limits compounding: a macro can only be learned if a development task exercises it.
- The evidence key is self-generated: it proves integrity of the bundle, not the author's identity.
- This is not AGI, not VAGI, and not unrestricted recursive self-improvement. It is one measured,
  governed loop in a constructed domain.

## Reproduce

```bash
python3 -m cain.cain2027.e133.cli campaign --seed 128 --generations 4
python3 artifacts/e133/verify_e133_offline.py artifacts/e133
```

The verifier imports no CAIN code. It re-applies every recorded program to the sealed inputs,
recomputes every accuracy, checks the answer commitment, the library expansion chain, the Merkle
root and the signature.
