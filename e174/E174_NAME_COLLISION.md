# E174 name collision (recorded 2026-11-24)

Two sessions used the label E174 in `artifacts/e174/` at the same time.

- **E174 (real benchmarks)** — claimed in `EVOLUTION174_COORDINATION.md` (commit `333fc80ae`), preregistration committed `17b6c3a5f`, frozen 12:52:48Z (sha256 `e806bf47…`), run 12:52:49Z–13:17:58Z. This is the study published as `e174-harder-benchmarks-2026-11-24`.
- **E174 "CAIN Governed Crucible"** — another session; never committed or published here. At 12:55:29Z it overwrote `E174_PREREGISTRATION.json` with its own preregistration. Its files are preserved unmodified: `E174_CRUCIBLE_PREREGISTRATION.json`, `E174_CRUCIBLE_RESULTS.json`, `E174_CRUCIBLE_TAMPER_RESULTS.json`, `E174_NEGATIVE_RESULTS.md`, `E174_OFFLINE_VERIFIER.py`, `E174_MANIFEST.sha256`, `E174_SIGNATURES/`, `e174_anthropic_ledger.jsonl`.
- The real-benchmarks offline verifier detected the overwrite (preregistration hash mismatch) and refused to publish; the frozen preregistration was restored byte-for-byte from commit `17b6c3a5f`.
- The Crucible session may also have written `E174_FINAL_REPORT.md`, `E174_STATISTICAL_ANALYSIS.json` or `E174_VERIFICATION_RESULTS.json` before 13:18:19Z, when the real-benchmarks build wrote files of those names; any such Crucible versions were not committed and could not be recovered.
