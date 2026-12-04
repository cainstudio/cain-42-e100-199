# CAIN-42 E143 — Phase 0 Forensic Baseline

**FIRME AI CORPORATION · CAIN-42 · E143 · audited 2026-11-22 10:35–10:55Z**
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · neural weights modified: NO · paid API spend: $0.00

Everything below was re-run or re-fetched by this session; nothing is copied from the E142 report without a check.

## 1. Repository

| Item | Observed |
|---|---|
| Repository | `/root/cain-studio-platform` |
| Branch | `evolution-79` (E141 and E142 were committed here; E143 continues on it) |
| HEAD at audit start | `4824b2bfa` (an hourly "E127 top evidence refresh" cron commits to this branch; HEAD moves during the session) |
| E142 commits | `f0d7c6f5b` (sealed bundle), `4a08b365f` (production replication) |
| Working tree | ~7,300 modified/untracked paths, almost all from other sessions' generators (homepages, ledgers, evidence pages). E143 commits only its own paths (`git commit -- <paths>`). |
| Concurrent sessions | yes (cron + other evolutions). E143 claims are in `EVOLUTION143_COORDINATION.md`. |

## 2. E142 sealed bundle

| Check | Result |
|---|---|
| `python3 -I artifacts/e142/verify_e142_offline.py artifacts/e142` | **16/16 PASS** (event chain 12,396 events; 1,687 verdict signatures; 1,641 verdict statistics recomputed; 12 confirmatory tests recomputed; 0 zero p-values) |
| Merkle root (`artifacts/e142/MERKLE_ROOT.txt`) | `58b9bff07fc2294140a8f67484b35e87bb4e00b634acfa274bbd4e3cc156eeab` |
| Merkle root printed in `E142_FINAL_REPORT.md` | `63897562b21b1643…` — **mismatch.** The report was generated before the final reseal; the bundle's own file and manifest carry `58b9bff0…`. Disclosed here; the sealed bundle is not rewritten. |
| Public copy | `https://clawx.click/evidence/e142-open-world-discovery-2026-11-22/MANIFEST.json` byte-identical to local (`e72e921b…`); public verifier byte-identical (`14d09af4…`). |
| Gate matrix | **21 PASS / 11 PARTIAL / 5 FAIL / 2 BLOCKED** (39 gates). The E143 prompt quotes "19 / 12 / 5 / 3"; that is **not** what the bundle says. The bundle is authoritative. |
| Primary results recomputed | yes, by the verifier (`confirmatory_analysis_recompute`, 12 tests, 0 mismatches). OW1, OW2, OW3b, OW4, H3 SUPPORTED; OW3, OW5, OW5b, OW6, OW7, H2, H4 NOT SUPPORTED; H1 FAIL. |

## 3. E142 production replication

| Check | Result |
|---|---|
| `verify_e142_replication.py artifacts/e142-replication` | **38/38 PASS** |
| Experiments | 386 rows in `experiments.jsonl` (393 contrast rows across OW1–OW4; the prompt's "378" is an earlier count) |
| Results | OW1 104 exp (73/21/10) SUPPORTED · OW2 105 (93/7/5) SUPPORTED · OW3b 51 (38/12/1) SUPPORTED · OW4 108 (44/19/45) SUPPORTED · **OW3 25 exp UNDERPOWERED** |
| Not tested there | OW5–OW7 (`ow_rsi` is not opened on the production engine) and H1–H4 (frozen) |

## 4. Which E142 RSI tests remain sealed

All of them. OW5/OW5b/OW6/OW7 exist only in the sealed bundle (20 experiments each, analysis cutoff 2026-11-22T04:41:06Z). No later data was added. E143 does not re-open them; it preregisters new hypotheses (R1–R5) on a redesigned loop.

## 5. Scheduler, worker, evaluator, event stream (production engine)

| Item | Observed (`e141ctl status`, `systemctl`) |
|---|---|
| Service | `cain-e141-research` **active**, since 2026-11-22 05:52:54Z, 0 restarts |
| Supervisor | alive, mode ALWAYS_ON, kill switch off, 9 supervisor starts on this store, 1 host boot seen |
| Workers | 3 alive (AGI_LAB 1, RSI_LAB 1, ANY 1) |
| Experiments | 4,270 created: 4,060 VERIFIED, 150 PARTIAL, 35 REJECTED, 25 queued |
| Live API | `GET /api/v1/e141/status` 200; `/events` 200 (head seq 28,947, hash-chained); `/stream` SSE replays from `Last-Event-ID` |
| Host | 8 vCPU, 30 GB RAM (19 GB available), disk 72 % used (163 GB free), load ≈ 8.7 (shared with other services) |
| Persistent supervisor | **yes** for the production engine (systemd). Reboot recovery not yet demonstrated. |

## 6. Live websites

| Site | HTTP | E142 block | E141 block | "AGI … NOT ESTABLISHED" occurrences |
|---|---|---|---|---|
| cainstudio.online | 200 (1.5 MB) | present | present | 15 |
| mcpgate.online | 200 (0.56 MB) | present | present | 14 |
| clawx.click | 200 (0.52 MB) | present | present | 14 |

Static homepage files are served directly from the repository (`platform-gateway/frontend/index.html`, `platform-gateway/frontend/mcpgate_home.html`, `clawx-site/index.html`); a write is live immediately. There is **no shared publication sequence or snapshot id** across the three sites today — each block is written by its own generator.

## 7. What does not exist yet (E143 must build or must not claim)

- No two-minute publication engine; the homepages change only when a generator is run.
- No multi-view visitor experience; every visit shows the same stacked blocks.
- No RSI result that beats G0, compute-matched random search, a no-memory or a reset-proposer control.
- No official benchmark run since E140 (ARC-AGI-1 public 17/400, contamination not excluded); ARC-AGI-2 private, ARC-AGI-3, SWE-bench Pro, OSWorld are BLOCKED (no authorized access, no paid budget).
- No independent reproduction (0). Evaluator keys are self-generated (integrity, not identity).

## 8. Decision

The baseline verifies. E143 proceeds on `evolution-79`, extends the E141 engine with one new family (`rsi143`, inert unless an instance allows it), runs it as an isolated instance (`/root/.cain-e143`) so the production service is never restarted or killed by this session, and preserves every E142 artifact unchanged.
