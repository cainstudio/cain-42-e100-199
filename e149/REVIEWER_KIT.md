# E149 Reviewer Kit

You do not need CAIN code or our word. Everything below runs with Python 3 standard library.

1. **Integrity and recomputation (no CAIN imports, no third-party packages):**
   `python3 -I offline_verifier_verify_e149_offline.py .`
   Checks the signed manifest, Merkle root, preregistration hash, that the preregistration commit precedes the
   salt, the salt commitment, all 384 evaluator signatures (pure-Python Ed25519), and recomputes the primary,
   secondary, held-out and mechanism verdicts from the raw rows in `raw/blocks.jsonl`.
2. **Re-run the experiment yourself:** `git archive 536ce69f1` of the CAIN repository (or the frozen files whose
   hashes are in `preregistration.json`), Python with numpy 2.5.3, then
   `python3 scripts/evolution149/run_e149_eval.py --code . --prereg artifacts/e149/preregistration.json --out out --salt-hex <salt from raw/run.json>`.
   Compare `out/blocks.jsonl` with `raw/blocks.jsonl` after removing the `signature` fields.
3. **Blind review:** we have not given any external reviewer the result in advance; if you want to review blind,
   use step 2 with your own fresh salt (omit `--salt-hex`) and analyse with `scripts/evolution149/analyze_e149.py`.

What this does not show: that the task family matters outside this constructed domain, that the improvement is
recursive, or anything about AGI. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
