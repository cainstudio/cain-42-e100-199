# E148 Independent Reviewer Kit

Requires Python 3.10+ and `pip install cryptography` (zero CAIN imports).
Download all files in `MANIFEST.json` from `https://clawx.click/evidence/e148-confirmatory-rsi-2026-11-22/` and run:

    python3 -I offline_verifier/verify_e148_offline.py .

This verifies Ed25519 signatures, SHA-256 hashes, Merkle root, preregistration & candidate immutability,
and recomputes primary, held-out, and replication statistics directly from raw block records.
