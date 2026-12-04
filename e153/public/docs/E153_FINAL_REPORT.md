# E153 Final Report — The Capability-Bearing Recursive Organism

CAIN-42 · FIRME AI CORPORATION · Evolution 153 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `ff87ab4056d025b1304cc71d0de6b583ddff5887f125af4c0f42001969738c7b`. Public bundle Merkle root `cb09c66ed148379ba7c221c3b1d76c5bc464bae74934b6f67ea161eaf6a312c8`. Promotion: **NOT_PROMOTED**.

## Claims ladder (separate claims, never one RSI score)
* **code generation:** True
* **algorithmic modification:** True
* **executable mechanism:** True
* **task level capability improvement:** True
* **recursive improvement:** False
* **within harness transfer:** False
* **cross domain transfer:** NOT_TESTED (one harness)
* **independently replicated:** True

## Development
216 candidates (classes {"ALGORITHM_CHANGE": 179, "INVALID_AFTER_REPAIR": 6, "NON_BEHAVIOURAL": 28, "INVALID_RUNTIME": 2, "NO_CHANGE": 1}); accepted {"A": [1], "B": [2], "Con": [2], "Coff": [1], "D": [], "Ccur": [1]}; rejected {"A": [2, 3], "B": [1, 3], "Con": [1, 3], "Coff": [2, 3], "D": [1, 2, 3], "Ccur": [2, 3]}; origin by arm {"A": {"serial": [36, 1]}, "B": {"independent": [36, 1]}, "Con": {"independent": [30, 1], "integrated": [6, 0]}, "Coff": {"independent": [30, 1], "integrated": [6, 0]}, "D": {"independent": [30, 0], "integrated": [6, 0]}, "Ccur": {"independent": [30, 1], "integrated": [6, 0]}}.
Reusable modules: **4**; libraries {"A": 0, "B": 1, "Con": 1, "Coff": 1, "D": 0, "Ccur": 1}. Model spend $0.58 ({"curriculum": 3, "extract": 5, "integrate": 24, "propose": 192, "repair": 78}).

## Hypotheses
| ID | Verdict | Detail |
|---|---|---|
| H1 | `SUPPORTED` | dU 0.009343, p 1.332e-07; gain part +0.00756 (p 1.61e-05), budget part +0.00178; discoveries 58 vs 31; evaluations 638 vs 745  |
| H2 | `NOT_SUPPORTED` | dU -0.000777, p 0.7021; gain part +0.00053 (p 0.36), budget part -0.00130; discoveries 58 vs 52; evaluations 638 vs 560  |
| H3_A1 | `NOT_SUPPORTED` | dU -0.006693, p 0.9999; gain part -0.01215 (p 1), budget part +0.00545; discoveries 31 vs 74; evaluations 745 vs 1072  |
| H3_B2 | `NOT_SUPPORTED` | dU 0.00291, p 0.02229; gain part -0.00628 (p 1), budget part +0.00919; discoveries 53 vs 74; evaluations 520 vs 1072  |
| H3_Ccur1 | `UNDERPOWERED` | dU 0.00025, p 0.3789; gain part +0.00025 (p 0.379), budget part +0.00000; discoveries 78 vs 74; evaluations 1072 vs 1072  |
| H3_Coff1 | `NOT_SUPPORTED` | dU 0.003427, p 0.00506; gain part -0.00511 (p 1), budget part +0.00853; discoveries 52 vs 74; evaluations 560 vs 1072  |
| H3_Con2 | `NOT_SUPPORTED` | dU 0.00265, p 0.0353; gain part -0.00458 (p 0.999), budget part +0.00723; discoveries 58 vs 74; evaluations 638 vs 1072  |
| H4_A1 | `NOT_SUPPORTED` | dU -0.010991, p 0.9971; gain part -0.01645 (p 1), budget part +0.00546; discoveries 10 vs 24; evaluations 744 vs 1072  |
| H4_B2 | `UNDERPOWERED` | dU 0.001165, p 0.3076; gain part -0.00805 (p 1), budget part +0.00921; discoveries 19 vs 24; evaluations 519 vs 1072  |
| H4_Ccur1 | `UNDERPOWERED` | dU 0.00077, p 0.3336; gain part +0.00077 (p 0.334), budget part +0.00000; discoveries 27 vs 24; evaluations 1072 vs 1072  |
| H4_Coff1 | `UNDERPOWERED` | dU 3e-05, p 0.4957; gain part -0.00850 (p 0.999), budget part +0.00853; discoveries 20 vs 24; evaluations 560 vs 1072  |
| H4_Con2 | `NOT_SUPPORTED` | dU -0.000319, p 0.5496; gain part -0.00723 (p 0.997), budget part +0.00691; discoveries 21 vs 24; evaluations 658 vs 1072  |
| H5 | `NOT_SUPPORTED` | dU -0.0024, p 0.9425; gain part +0.00483 (p 0.000779), budget part -0.00723; discoveries 78 vs 58; evaluations 1072 vs 638  |
| H6_A | `NOT_TESTABLE` | fewer than two accepted generations |
| H6_B | `NOT_TESTABLE` | fewer than two accepted generations |
| H6_Ccur | `NOT_TESTABLE` | fewer than two accepted generations |
| H6_Coff | `NOT_TESTABLE` | fewer than two accepted generations |
| H6_Con | `NOT_TESTABLE` | fewer than two accepted generations |
| H6_D | `NOT_TESTABLE` | fewer than two accepted generations |
| H7_A | `FAIL` | retention 0.4054, lost 44, gained 1 |
| H7_B | `FAIL` | retention 0.6351, lost 27, gained 6 |
| H7_Ccur | `PASS` | retention 0.973, lost 2, gained 6 |
| H7_Coff | `FAIL` | retention 0.6351, lost 27, gained 5 |
| H7_Con | `FAIL` | retention 0.6486, lost 26, gained 10 |
| H7_D | `NOT_TESTABLE` | final identical to G0 |
| H8 | `SUPPORTED` |  |
| H9_A | `PASS` |  |
| H9_B | `FAIL` |  |
| H9_Ccur | `PASS` |  |
| H9_Coff | `PASS` |  |
| H9_Con | `PASS` |  |
| H9_D | `NOT_TESTABLE` | final identical to G0 |
| H10 | `SUPPORTED` | dU 0.005412, p 0.00356; gain part +0.00355 (p 0.0399), budget part +0.00186; discoveries 23 vs 13; evaluations 632 vs 744  |
| H11_A1 | `NOT_SUPPORTED` |  |
| H11_B2 | `SUPPORTED` |  |
| H11_Ccur1 | `UNDERPOWERED` |  |
| H11_Coff1 | `SUPPORTED` |  |
| H11_Con2 | `SUPPORTED` |  |
| H12 | `DESCRIPTIVE` |  |

## Deviations and disclosures
* The proposal focus in development used Python hash(arm), which is randomised per process, so the sequence of proposal focuses is not reproducible from the seeds.
* The development script was run once, without a prior smoke run.

## Limits
* all task families are constructed identification problems inside one harness: H4 is within-harness family transfer, NOT cross-domain transfer (G17 PARTIAL)
* no outside reviewer, one host and administrative domain (G28 disclosed)
* external benchmarks BLOCKED
* source code is never published (owner directive)
