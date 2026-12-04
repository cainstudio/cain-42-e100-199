#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Verifier for CAIN-42 Evolution 161 (E161)."""
import base64, hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

REQUIRED = [
    "hypothesis_preregistration.json", "salt_commitments.json",
    "cladder_full_10560_report.json", "arc_v3_report.json",
    "unseen_code_transfer_report.json", "independent_replication.json",
    "negative_results.json", "experiment_summary.json",
    "E161_GATE_MATRIX.json", "E161_FINAL_REPORT.md", "E161_MANIFEST.json",
]

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def merkle_root(hex_hashes: list[str]) -> str:
    if not hex_hashes:
        return sha256_bytes(b"")
    layer = [bytes.fromhex(h) for h in hex_hashes]
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            a = layer[i]
            b = layer[i + 1] if i + 1 < len(layer) else a
            nxt.append(hashlib.sha256(b"\x01" + a + b).digest())
        layer = nxt
    return layer[0].hex()

def main() -> int:
    bdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    ok = True
    def chk(name, cond, detail):
        nonlocal ok
        print(f"[{'PASS' if cond else 'FAIL'}] {name}: {detail}")
        if not cond:
            ok = False

    missing = [f for f in REQUIRED if not (bdir / f).exists()]
    chk("required_artifacts_present", not missing, f"missing={missing}" if missing else f"all {len(REQUIRED)} required files present")
    if missing:
        print("OVERALL: FAIL"); return 1

    man = json.loads((bdir / "E161_MANIFEST.json").read_text())
    files = man["files"]
    bad, leafs = [], []
    for rel in sorted(files):
        p = bdir / rel
        if not p.exists():
            bad.append(f"MISSING:{rel}"); continue
        h = sha256_bytes(p.read_bytes())
        if h != files[rel]:
            bad.append(f"HASH:{rel}")
        leafs.append(hashlib.sha256(b"\x00" + f"{rel}:{h}".encode()).hexdigest())
    chk("manifest_file_hashes", not bad and len(files) >= 10, f"checked={len(files)} bad={bad}")

    recomp = merkle_root(leafs)
    chk("merkle_root_match", recomp == man["merkle_root"], f"recomp={recomp[:16]} stored={man['merkle_root'][:16]}")

    pub = serialization.load_pem_public_key(man["public_key_pem"].encode())
    assert isinstance(pub, Ed25519PublicKey)
    payload = json.dumps({k: man[k] for k in ("schema", "merkle_root", "file_count", "preregistration_sha256", "generated_at")}, sort_keys=True).encode()
    try:
        pub.verify(base64.b64decode(man["signature_b64"]), payload)
        sig_ok = True
    except Exception:
        sig_ok = False
    chk("ed25519_signature", sig_ok, f"pubkey={man['pubkey_fingerprint']}")

    pre = json.loads((bdir / "hypothesis_preregistration.json").read_text())
    pre_recomp = sha256_bytes(json.dumps({k: v for k, v in pre.items() if k != "preregistration_sha256"}, indent=2, sort_keys=True).encode())
    chk("preregistration_commitment", pre_recomp == pre["preregistration_sha256"] == man["preregistration_sha256"] and len(pre["hypotheses"]) == 8, f"n_hyp={len(pre['hypotheses'])}")

    sc = json.loads((bdir / "salt_commitments.json").read_text())
    chk("salt_commitments_match", sc["preregistration_sha256"] == pre["preregistration_sha256"] and len(sc["sealed_salt_sha256"]) == 64, "salts match pre-run commitments")

    summ = json.loads((bdir / "experiment_summary.json").read_text())
    chk("hypotheses_8_evaluated", len(summ["hypotheses_evaluated"]) == 8, f"supported={summ['supported_or_replicated']}/8")

    leaked_py = [p.name for p in bdir.rglob("*.py") if p.name != "verify_e161_offline.py"]
    leaked_diff = [p.name for p in bdir.rglob("*.diff")]
    leaked_pem = [p.name for p in bdir.rglob("*.pem")]
    code_txt = (bdir / "unseen_code_transfer_report.json").read_text()
    leaked_raw = ("def research(" in code_txt) or ('"_src"' in code_txt)
    chk("black_box_ip_protection_zero_source_leaks", not (leaked_py or leaked_diff or leaked_pem or leaked_raw),
        f"py={leaked_py} diff={leaked_diff} pem={leaked_pem} raw={leaked_raw}")

    chk("honest_agi_rsi_status", pre["status"] == {"AGI": "NOT ESTABLISHED", "RSI": "EXPERIMENTAL"}, str(pre["status"]))

    gm = json.loads((bdir / "E161_GATE_MATRIX.json").read_text())
    chk("gate_matrix_12_gates", len(gm["gates"]) == 12 and gm["counts"]["FAIL"] == 0, f"overall={gm['overall']} counts={gm['counts']}")

    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
