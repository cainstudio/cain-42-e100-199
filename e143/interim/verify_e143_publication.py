#!/usr/bin/env python3
"""Verify a published E143 constellation snapshot and its publication log (no CAIN imports).

  python3 -I verify_e143_publication.py https://cainstudio.online/   (or a local directory)

Checks: snapshot signature by the publisher key; snapshot id = SHA-256 of the signed body; the
log's hash chain and per-record signatures; the snapshot's id appears in the log; exactly 30
views with 30 distinct layouts; the mandatory status line; every chart block has provenance.
A valid signature shows the snapshot is what the publisher signed, not that the science is right.
"""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=float).encode()


def get(base: str, name: str):
    if base.startswith("http"):
        req = urllib.request.Request(base.rstrip("/") + "/" + name, headers={"User-Agent": "e143-verifier"})
        return json.loads(urllib.request.urlopen(req, timeout=30).read())
    return json.loads((Path(base) / name).read_text())


def ok_sig(pub, sig, msg) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(sig), msg)
        return True
    except Exception:
        return False


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else "https://cainstudio.online/"
    snap, log = get(base, "e143-constellation.json"), get(base, "e143-publication-log.json")
    res = []
    sid, sig = snap.pop("snapshot_id"), snap.pop("snapshot_signature")
    body = canon(snap)
    pub = snap["publisher_pubkey"]
    res.append(("snapshot_id_is_body_hash", hashlib.sha256(body).hexdigest() == sid))
    res.append(("snapshot_signature", ok_sig(pub, sig, body)))
    recs = log["records"]
    chain = True
    for a, b in zip(recs, recs[1:]):
        chain &= b["prev_hash"] == a["hash"]
    for r in recs:
        core = {k: r[k] for k in r if k not in ("hash", "signature")}
        chain &= hashlib.sha256(canon(core)).hexdigest() == r["hash"] and ok_sig(log["publisher_pubkey"], r["signature"], r["hash"].encode())
    res.append(("publication_log_chain_and_signatures", chain and log["publisher_pubkey"] == pub))
    res.append(("snapshot_recorded_in_log", any(r["snapshot_id"] == sid for r in recs)))
    v = snap["views"]
    res.append(("thirty_views_thirty_layouts", len(v) == 30 and len({x["layout"] for x in v}) == 30))
    st = snap["status"]
    res.append(("status_line", st["agi"] == "NOT ESTABLISHED" and st["rsi"] == "EXPERIMENTAL"))
    res.append(("chart_provenance", all(b.get("prov", {}).get("evidence") for x in v for b in x["blocks"]
                                        if b["type"] not in ("tiles", "list"))))
    for name, good in res:
        print(("PASS " if good else "FAIL ") + name)
    print(f"\npublication #{snap['publication_seq']} at {snap['published_at']} ({', '.join(snap['change_class'])}); "
          f"{sum(g for _, g in res)}/{len(res)} checks passed")
    return 0 if all(g for _, g in res) else 1


if __name__ == "__main__":
    sys.exit(main())
