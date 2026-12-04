#!/usr/bin/env python3
"""Standalone offline verifier for the CAIN-42 E143 RSI study bundle.

Imports no CAIN code (stdlib + cryptography). Checks:
  1. manifest file hashes, Merkle root, Ed25519 manifest signature;
  2. the event log is an unbroken SHA-256 chain with monotonic sequence numbers;
  3. every rsi143 verdict carries a valid Ed25519 signature by the evaluator key;
  4. each verdict's paired statistics recompute from its per-instance sealed scores;
  5. the confirmatory analysis R1-R5 recomputes from experiments.jsonl (experiment-level
     wins/losses/ties, mean difference, one-sided sign-test log10 p, Holm decisions, verdicts);
  6. the analysis used exactly the verified experiments up to the frozen cutoff, the
     treatment never received more episodes than a control, and no p value is zero;
  7. preregistration commit precedes every experiment; status invariants hold.
Integrity is not truth: a valid signature shows the evidence is unchanged since signing by a
self-generated key, not that the science is right.

  python3 -I verify_e143_offline.py <bundle_dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

GENESIS = "0" * 64
PRACTICAL = 0.02
RESULTS: list = []
TESTS = {"R1": ("train", "integrate", "G0"), "R2": ("train", "integrate", "random"),
         "R3": ("train", "integrate", "select"), "R4": ("train", "integrate", "integrate_nomem"),
         "R5": ("heldout", "inherited", "fresh")}


def check(ok, name, detail=""):
    RESULTS.append((bool(ok), name, detail))


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=float)


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(leaves):
    if not leaves:
        return hashlib.sha256(b"").hexdigest()
    level = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in leaves]
    while len(level) > 1:
        level = [hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest() if i + 1 < len(level) else level[i]
                 for i in range(0, len(level), 2)]
    return level[0].hex()


def ed_ok(pub, sig, msg: bytes) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(sig), msg)
        return True
    except Exception:
        return False


def log10_sign_p(w, l):
    n = w + l
    if n == 0:
        return 0.0
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2) for i in range(w, n + 1)]
    m = max(logs)
    return (m + math.log(sum(math.exp(x - m) for x in logs))) / math.log(10)


def mean(x):
    return sum(x) / len(x)


def jl(p: Path):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def scores(v, which):
    return v["instance_scores"] if which == "train" else v["heldout_instance_scores"]


def recompute(rows, need):
    res = {}
    for tid, (which, t, c) in TESTS.items():
        diffs = [mean(scores(x["verdict"], which)[t]) - mean(scores(x["verdict"], which)[c]) for x in rows]
        w = sum(1 for d in diffs if d > 1e-12)
        l = sum(1 for d in diffs if d < -1e-12)
        res[tid] = {"n": len(diffs), "wins": w, "losses": l, "ties": len(diffs) - w - l,
                    "mean": mean(diffs) if diffs else None, "lp": round(log10_sign_p(w, l), 4)}
    order = sorted(res, key=lambda k: res[k]["lp"])
    stop = False
    for i, k in enumerate(order):
        sig = (not stop) and 10 ** res[k]["lp"] <= 0.05 / (len(order) - i)
        stop = stop or not sig
        r = res[k]
        r["holm"] = sig
        if r["n"] < need:
            r["verdict"] = "UNDERPOWERED"
        elif sig and r["mean"] > 0:
            r["verdict"] = "SUPPORTED" if r["mean"] >= PRACTICAL else "SUPPORTED (significant but small)"
        elif r["mean"] is not None and r["mean"] < 0 and r["losses"] > r["wins"]:
            r["verdict"] = "NOT SUPPORTED (treatment worse)"
        else:
            r["verdict"] = "NOT SUPPORTED"
    return res


def main() -> int:
    b = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent)
    man = json.loads((b / "MANIFEST.json").read_text())
    pub = (b / "evidence_pubkey.txt").read_text().strip()
    bad = [f for f, h in man["files"].items() if not (b / f).exists() or sha_file(b / f) != h]
    check(not bad, "manifest_file_hashes", f"{len(man['files'])} files, mismatched: {bad[:5]}")
    root = merkle([man["files"][k] for k in sorted(man["files"])])
    check(root == man["merkle_root"] == (b / "MERKLE_ROOT.txt").read_text().strip(), "merkle_root", root)
    body = {k: man[k] for k in sorted(man) if k != "signature"}
    check(man.get("evidence_pubkey") == pub and ed_ok(pub, man["signature"], canon(body).encode()), "manifest_signature", pub[:16])

    events = jl(b / "events.jsonl")
    prev, ok, where = GENESIS, True, None
    for e in events:
        eb = {k: e[k] for k in ("event_id", "ts", "type", "evolution", "experiment_id", "worker_id", "provenance",
                                "verification_state", "artifact_ref", "data", "prev_hash")}
        if e["prev_hash"] != prev or hashlib.sha256(canon(eb).encode()).hexdigest() != e["hash"]:
            ok, where = False, e["seq"]
            break
        prev = e["hash"]
    check(ok, "event_chain", f"{len(events)} events, head {prev[:16]}" + (f", broken at {where}" if where else ""))
    seqs = [e["seq"] for e in events]
    check(seqs == sorted(seqs) and len(set(seqs)) == len(seqs), "event_sequence_monotonic", str(len(seqs)))

    exps = jl(b / "experiments.jsonl")
    sig_bad, stat_bad, zero_p = [], [], 0
    for x in exps:
        v = x.get("verdict")
        if not v:
            continue
        vb = {k: v[k] for k in sorted(v) if k not in ("signature", "evaluator_pubkey")}
        if v.get("evaluator_pubkey") != pub or not ed_ok(pub, v.get("signature", ""), canon(vb).encode()):
            sig_bad.append(x["id"])
        if str(v.get("p_sign_display", "")).strip() in ("0", "0.0") or (
                "log10_p_sign" in v and not math.isfinite(v["log10_p_sign"])):
            zero_p += 1
        if v.get("state") == "VERIFIED":
            sc = v["instance_scores"]
            d = [a - c for a, c in zip(sc["integrate"], sc["G0"])]
            w, l = sum(1 for z in d if z > 1e-12), sum(1 for z in d if z < -1e-12)
            if w != v["wins"] or l != v["losses"] or abs(mean(d) - v["effect"]) > 1e-5 or abs(log10_sign_p(w, l) - v["log10_p_sign"]) > 1e-3:
                stat_bad.append(x["id"])
            for arm, vals in sc.items():
                if abs(mean(vals) - v["summary"][arm]) > 1e-5:
                    stat_bad.append((x["id"], arm))
    check(not sig_bad, "verdict_signatures", f"{sum(1 for x in exps if x.get('verdict'))} verdicts, bad: {sig_bad[:5]}")
    check(not stat_bad, "verdict_statistics_recompute", f"mismatches: {stat_bad[:5]}")

    an = json.loads((b / "E143_ANALYSIS.json").read_text())
    cut = an["analysis_cutoff"]
    rows = [x for x in exps if x["family"] == "rsi143" and x["kind"] == "primary" and x["state"] == "VERIFIED"
            and x.get("verified_at") and x["verified_at"] <= cut["frozen_at"]]
    check(sorted(x["id"] for x in rows) == sorted(an["experiment_ids"]), "analysis_uses_frozen_verified_set",
          f"{len(rows)} experiments verified by {cut['frozen_at']}")
    rec = recompute(rows, an["required_experiments"])
    mism = [k for k in TESTS if (rec[k]["wins"], rec[k]["losses"], rec[k]["ties"], rec[k]["verdict"], rec[k]["holm"]) !=
            (an["tests"][k]["wins"], an["tests"][k]["losses"], an["tests"][k]["ties"], an["tests"][k]["verdict"],
             an["tests"][k]["holm"]["holm_significant"]) or abs(rec[k]["lp"] - an["tests"][k]["log10_p"]) > 1e-3
            or (rec[k]["mean"] is not None and abs(rec[k]["mean"] - an["tests"][k]["mean_diff"]) > 1e-5)]
    check(not mism, "confirmatory_R1_R5_recompute", f"mismatches: {mism}")
    over = [x["id"] for x in rows if x["verdict"]["episodes"]["integrate"] > min(
        x["verdict"]["episodes"][a] for a in ("select", "random"))]
    check(not over, "treatment_compute_never_above_controls", f"violations: {over[:5]}")
    check(zero_p == 0 and all(math.isfinite(t["log10_p"]) for t in an["tests"].values()), "no_zero_p_values", str(zero_p))
    pc = an.get("preregistration_committed_at")
    first = min((x["created_at"] for x in exps if x["family"] == "rsi143"), default=None)
    check(pc and first and pc <= first, "preregistration_precedes_experiments", f"prereg {pc}, first experiment {first}")
    st = an["status"]
    check(st["agi"] == "NOT ESTABLISHED" and st["rsi"] == "EXPERIMENTAL" and st["neural_weights_modified"] is False
          and st["paid_api_usd"] == 0.0 and st["independent_reproductions"] == 0, "status_invariants", json.dumps(st))
    for okk, name, det in RESULTS:
        print(("PASS " if okk else "FAIL ") + name + (f"  [{det}]" if det else ""))
    n_ok = sum(1 for r in RESULTS if r[0])
    print(f"\n{n_ok}/{len(RESULTS)} checks passed; {len(RESULTS) - n_ok} failed")
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
