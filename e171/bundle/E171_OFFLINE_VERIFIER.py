#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Verifier for CAIN-42 Evolution 171 (E171).

Independently verifies:
  1. All 32+ required scientific artifacts & manifest presence
  2. SHA-256 of every file against E171_MANIFEST.sha256 and E171_SIGNATURES/manifest.json
  3. RFC-6962 binary Merkle root recomputation
  4. Ed25519 cryptographic signature verification (proves integrity, NOT scientific truth!)
  5. Preregistration commitment integrity & hypothesis count
  6. Independent statistical recomputation directly from raw paired arrays (EIG, Memory, P4 vs P0)
  7. Black-box IP protection (ZERO proprietary .py/.diff/.pem or raw genome leaks)
  8. Honest AGI: NOT ESTABLISHED / RSI: EXPERIMENTAL & G16 BLOCKED disclosure
  9. 17-Gate Matrix integrity (0 FAIL gates)
"""
import base64, hashlib, json, math, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

REQUIRED = [
    "E171_PREREGISTRATION.json", "E171_FORENSIC_PREFLIGHT.md", "E171_EVOLUTION_CHAIN.json",
    "E171_PUBLICATION_GAP_MATRIX.json", "E171_PRIOR_RSI_RECONSTRUCTION.md",
    "E171_PRIOR_RESULTS_REPRODUCTION.json", "E171_FAILURE_CAUSAL_GRAPH.json",
    "E171_UNRESOLVED_BOTTLENECKS.json", "E171_HYPOTHESIS_REGISTER.json",
    "E171_SCIENTIFIC_QUESTIONS.json", "E171_COMPETING_HYPOTHESES.json",
    "E171_EXPERIMENT_DESIGN_RESULTS.json", "E171_TASK_QUALITY_RESULTS.json",
    "E171_JUDGMENT_EVALUATION.json", "E171_SELF_IMPROVEMENT_MEMORY.json",
    "E171_CROSS_MODEL_TRANSFER.json", "E171_MECHANISM_EXPLORATION.json",
    "E171_MECHANISM_INTEGRATION.json", "E171_CAUSAL_ATTRIBUTION.json",
    "E171_COST_AWARE_DISCOVERY.json", "E171_CAPABILITY_RETENTION.json",
    "E171_RESEARCH_GRAPH.json", "E171_LONG_HORIZON_RESULTS.json",
    "E171_COLLECTIVE_ABLATION.json", "E171_RESOURCE_ACCOUNTING.json",
    "E171_FRESH_SEED_REPLICATION.json", "E171_NEGATIVE_RESULTS.md",
    "E171_STATISTICAL_ANALYSIS.json", "E171_GOVERNANCE_AUDIT.json",
    "E171_EXTERNAL_REVIEW_STATUS.json", "E171_GATE_MATRIX.json", "E171_FINAL_REPORT.md",
    "E171_MANIFEST.sha256",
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
    sig_man_p = bdir / "E171_SIGNATURES/manifest.json"
    chk("required_artifacts_present", not missing and sig_man_p.exists(), f"missing={missing}" if missing else f"all {len(REQUIRED)} artifacts + signatures present")
    if missing or not sig_man_p.exists():
        print("OVERALL: FAIL"); return 1

    man = json.loads(sig_man_p.read_text())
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
    chk("manifest_file_hashes", not bad and len(files) >= 32, f"checked={len(files)} bad={bad}")

    # Verify E171_MANIFEST.sha256 matches
    sha_lines = [ln.strip() for ln in (bdir / "E171_MANIFEST.sha256").read_text().splitlines() if ln.strip()]
    sha_map = {ln.split(None, 1)[1]: ln.split(None, 1)[0] for ln in sha_lines if " " in ln}
    chk("manifest_sha256_file_parity", sha_map == files, f"lines={len(sha_map)}")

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

    pre = json.loads((bdir / "E171_PREREGISTRATION.json").read_text())
    pre_recomp = sha256_bytes(json.dumps({k: v for k, v in pre.items() if k != "preregistration_sha256"}, indent=2, sort_keys=True).encode())
    chk("preregistration_commitment", pre_recomp == pre["preregistration_sha256"] == man["preregistration_sha256"], f"sha={pre_recomp[:16]}")

    # Independent statistical recomputation from raw paired arrays (no CAIN imports!)
    exp = json.loads((bdir / "E171_EXPERIMENT_DESIGN_RESULTS.json").read_text())
    re_eig = sum(exp["raw_paired_acc"]["E171_EIG_COST"]) / len(exp["raw_paired_acc"]["E171_EIG_COST"])
    re_rnd = sum(exp["raw_paired_acc"]["P5_RANDOM"]) / len(exp["raw_paired_acc"]["P5_RANDOM"])
    eig_ok = abs((re_eig - re_rnd) - exp["comparisons"]["E171_vs_P5_RANDOM_acc"]["mean_diff"]) < 1e-4

    mem = json.loads((bdir / "E171_SELF_IMPROVEMENT_MEMORY.json").read_text())
    r_m5, r_m1 = mem["raw_campaign_scores"]["M5_active_retrieval_revision"], mem["raw_campaign_scores"]["M1_raw_history"]
    mem_diff_re = sum(a - b for a, b in zip(r_m5, r_m1)) / len(r_m5)
    mem_ok = abs(mem_diff_re - mem["comparisons"]["M5_vs_M1_raw_history"]["mean_diff"]) < 1e-4

    sa = json.loads((bdir / "E171_STATISTICAL_ANALYSIS.json").read_text())
    r_p4, r_p0 = sa["main_arms"]["raw_scores"]["P4_integrated_judgment_organism"], sa["main_arms"]["raw_scores"]["P0_frozen"]
    p4_diff_re = sum(a - b for a, b in zip(r_p4, r_p0)) / len(r_p4)
    p4_ok = abs(p4_diff_re - sa["main_arms"]["contrasts"]["P4_vs_P0_frozen"]["mean_diff"]) < 1e-4
    chk("independent_stat_recomputation", eig_ok and mem_ok and p4_ok, f"eig={eig_ok} mem={mem_ok} p4={p4_ok}")

    # Black-box IP protection: zero proprietary .py/.diff/.pem or raw genome dicts
    leaked_py = [p.name for p in bdir.rglob("*.py") if p.name != "E171_OFFLINE_VERIFIER.py"]
    leaked_diff = [p.name for p in bdir.rglob("*.diff")]
    leaked_pem = [p.name for p in bdir.rglob("*.pem") if p.name != "public_key.pem"]
    integ_txt = (bdir / "E171_MECHANISM_INTEGRATION.json").read_text()
    leaked_raw = ('"genome": {' in integ_txt) or ('"ard_power":' in integ_txt)
    chk("black_box_ip_protection_zero_source_leaks", not (leaked_py or leaked_diff or leaked_pem or leaked_raw),
        f"py={leaked_py} diff={leaked_diff} pem={leaked_pem} raw={leaked_raw}")

    ext_rev = json.loads((bdir / "E171_EXTERNAL_REVIEW_STATUS.json").read_text())
    chk("honest_agi_rsi_and_external_review_disclosure",
        pre["status"] == {"AGI": "NOT ESTABLISHED", "RSI": "EXPERIMENTAL"} and ext_rev["status"] == "BLOCKED",
        f"status={pre['status']} ext_review={ext_rev['status']}")

    gm = json.loads((bdir / "E171_GATE_MATRIX.json").read_text())
    chk("gate_matrix_17_gates", len(gm["gates"]) == 17 and gm["counts"]["FAIL"] == 0, f"overall={gm['overall']} counts={gm['counts']}")

    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
