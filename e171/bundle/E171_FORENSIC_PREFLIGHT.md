# E171 Stage A — Forensic Preflight Report

- **Entity:** FIRME AI CORPORATION
- **Research Organism:** CAIN-42 (AGI–RSI superorganism)
- **Mandatory Public Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
- **Generated:** `2026-11-24T11:34:12Z`
- **Git Branch:** `evolution-79` · **HEAD:** `e5d7b193f80f8d8a16b9a8181738daf89c5ceb31` · **Dirty files:** `6975`
- **Latest Completed Evolution:** `E168` (`clawx-site/evidence/e168-generalization-firewall-2026-11-24`)
- **Latest Preregistered (Incomplete):** `E169` (`artifacts/e169/E169_PREREGISTRATION.json`; 0 sealed runs, explicitly documented as incomplete)
- **Latest Actively Running:** `E170` (`/root/.cain-e170/run.sh`, frozen commit `e15dbe9c4`, undisturbed — NOT cited as completed)

## Forensic Inventory (E165–E170)
| Evolution | Source | Prereg | Executed | Complete | Raw | Offline Verifier | Replicated | Published | Repo Parity | Status Note |
|---|---|---|---|---|---|---|---|---|---|---|
| E165 | True | True | True | True | True | True | True | True | PUBLISHED_ARCHIVE_ONLY_LOCAL_ARTIFACTS_ABSENT | PARTIAL |
| E166 | True | True | True | True | True | True | True | True | MATCH | PARTIAL |
| E167 | True | True | True | True | True | True | True | True | MATCH | INCONCLUSIVE |
| E168 | True | True | True | True | True | True | True | True | MATCH | PARTIAL |
| E169 | True | True | False | False | True | False | False | False | UNPUBLISHED | PREREGISTERED_ONLY_INCOMPLETE |
| E170 | True | True | True | False | True | False | False | False | UNPUBLISHED | ACTIVELY_RUNNING_DO_NOT_CITE |

## Why Public Surfaces Drifted Out of Sync
1. Separate static generators (`build_agi_rsi_portal.py`, `build_organism_timeline.py`, `add_evolution_changelog.py`) maintain independent hardcoded lists.
2. `rsi-record.json` omits E158–E161, E163–E165, and E168; `changelog.html` stops at E148/E155; `rsi-research-lab.html` stops at E167.
3. E171 Stage G resolves this by publishing a single canonical synchronized evolution chain across all 4 surfaces (`cainstudio.online`, `mcpgate.online`, `clawx.click`, and Hugging Face Space `vicentenoriega/CAIN-42`).
