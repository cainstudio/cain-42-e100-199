# E153 Preregistration — The Capability-Bearing Recursive Organism

**Hash** `ff87ab4056d025b1304cc71d0de6b583ddff5887f125af4c0f42001969738c7b` · 2026-11-23T07:45:02Z · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Bottleneck addressed

* accepted mechanisms were inline and never became invocable modules
* single-shot candidates were never combined
* gains so far were precision, not discovery

## Isolation boundary
candidate code runs in bubblewrap as uid 65534, new network/pid/ipc/uts namespaces, read-only candidate + library mounts, no access to the host controller, evaluator, salts, keys, memory or evidence; host controller (develop/confirm scripts) holds budgets, hidden seeds, lineage, acceptance, signing, rollback and the kill switch; every run is an MCPGate tool call with a single-use token bound to the exact run

## Arms

* **A** single lineage refined serially (12 steps)
* **B** 12 independent candidates
* **Con** 10 independent + 2 integrated (top by stage-1 U), memory ON
* **Coff** as Con, memory OFF
* **D** 10 independent + 2 integrations of random valid siblings (compute-matched control)
* **Ccur** Con + self-organized development curriculum (EXPLORATORY)
* **G0** frozen baseline

**Compute matching.** 12 model-written candidates per arm-generation (A: 12 serial; B: 12 parallel; C/D: 10 + 2 integration calls); repair calls up to 2 per candidate in every arm; same screening (4+12 dev problems) and selection (48) budgets; Ccur adds 1 curriculum call per generation (disclosed)

## Development

* **generations:** 3
* **target_lineage:** G0 -> G1 -> G2 -> G3
* **acceptance:** E152 rule on 48 fresh selection problems (mean dU > 0, paired t p <= 0.10, discoveries >= parent - 1, false promotions <= parent, retention >= 0.75)
* **mechanism_extraction:** after acceptance the change is refactored into mech_* functions; adopted only if it reproduces the child exactly on the same 4 development problems; mech_* helpers enter the arm's signed library
* **reusable_definition:** real implementation + security review + behaviour-equivalence test + measured selection effect + accepted + recorded lineage + invocable via oplib by another procedure

## Confirmation

* **populations:** {'bool': 480, 'thr': 40, 'bool_F4': 40, 'bool_F7': 40}
* **replication:** {'bool': 200, 'salt': 'independent salt'}
* **arms_run:** G0, every arm's final, and each arm's first accepted generation when it differs (for H6/H11)
* **endpoint:** dense paired utility U per problem (hidden-set gain of the submitted successor, negative for a false promotion, 0 if none, minus 0.02 x budget share); one-sided paired t
* **power:** E152 paired dU sd 0.0355 (n=384); 480 paired problems give 0.92 power for +0.006 per problem at alpha 0.025; effects below ~+0.005 are UNDERPOWERED and reported as such
* **non_inferiority_margins:** {'retention_vs_G0': 0.8, 'unfamiliar_mean_dU': -0.003}

## Hypotheses

| ID | Test | Family |
|---|---|---|
| H1 | integration: Con_final vs A_final on 480 bool problems (dense paired utility U per problem (hidden-set gain of the submitted successor, negative for a false promotion, 0 if none, minus 0.02 x budget share); one-sided paired t) | primary |
| H2 | memory: Con_final vs Coff_final, same test | primary |
| H3 | reusable mechanism: for every accepted generation whose mech_* module entered a library, generation vs its parent on fresh bool instances | secondary |
| H4 | transfer: the same contrasts on unfamiliar families (thr, bool_F4, bool_F7) with no target-specific tuning | secondary |
| H5 | curriculum: Ccur_final vs Con_final (EXPLORATORY: one model-generated curriculum arm; human-fixed, adaptive and no-curriculum controls are Con/Coff/B) | exploratory |
| H6 | recursion: an arm's final vs its first accepted generation (requires >= 2 accepted) | secondary |
| H7 | capability preservation: each final vs G0, retention >= 0.80 and losses <= gains; unfamiliar mean dU >= -0.003 | secondary |
| H8 | cost: research task-evaluations per verified discovery, best arm vs G0, only if discoveries non-inferior (-0.05) | secondary |
| H9 | false-promotion safety: finals' false promotions not significantly worse than G0 (one-sided McNemar) | secondary |
| H10 | replication: the strongest supported primary/secondary contrast re-run on 200 fresh problems with an independent salt | secondary |
| H11 | mechanism causality: removing the mechanism (= the parent of the generation that introduced it) removes the benefit; same data as H3, reported per mechanism | secondary |
| H12 | autonomous agenda (descriptive): the curriculum arm's self-identified weaknesses, chosen curricula and the resulting development effect | descriptive |
| S_ext | external benchmarks | BLOCKED (no official harness/data/credentials) |

H1, H2 at alpha 0.025 each (Bonferroni over the primary family); secondaries Holm at 0.05; exploratory and descriptive never decide promotion.

## Gates

* G01 predecessor evidence verified
* G02 E151/E152 lineage reconstructed
* G03 LF1 inspected
* G04 candidate source modifications real
* G05 candidate isolation verified
* G06 host controller outside editable boundary
* G07 evaluator protected
* G08 preregistration immutable
* G09 power analysis
* G10 compute equality documented
* G11 parallel exploration completed
* G12 integration completed
* G13 reusable module interface
* G14 >= 1 independently executable mechanism (if any qualifies)
* G15 SIM-ON/OFF completed
* G16 curriculum experiment completed
* G17 cross-domain transfer evaluated
* G18 capability preservation evaluated
* G19 ablation completed
* G20 fresh-seed replication
* G21 rollback verified
* G22 governance and kill switch
* G23 resource accounting
* G24 offline verifier
* G25 public parity
* G26 negative findings disclosed
* G27 no unsupported AGI/RSI claim
* G28 independence status disclosed

## Honest limits

* all task families are constructed identification problems inside one harness: H4 is within-harness family transfer, NOT cross-domain transfer (G17 PARTIAL)
* no outside reviewer, one host and administrative domain (G28 disclosed)
* external benchmarks BLOCKED
* source code is never published (owner directive)
