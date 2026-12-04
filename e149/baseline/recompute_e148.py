import json, math, random, statistics as st, sys
A = sys.argv[1]
def sign_p(w, l):
    n = w + l
    return sum(math.comb(n, k) for k in range(w, n + 1)) / 2 ** n
def perm_p(d, N=100000, seed=148):
    rnd = random.Random(seed); obs = sum(d); ge = 0
    for _ in range(N):
        if sum(x if rnd.random() < 0.5 else -x for x in d) >= obs - 1e-12: ge += 1
    return (ge + 1) / (N + 1)
def tcrit(df):  # one-sided .975 two-sided 95% t quantile via table-free approx (Cornish-Fisher)
    z = 1.959964; return z + (z**3 + z) / (4 * df) + (5*z**5 + 16*z**3 + 3*z) / (96 * df**2)
def summarize(name, blocks, key_c="g148_candidate", key_p="g147_parent", field="verified_discoveries"):
    c = [b["arms"][key_c][field] for b in blocks]; p = [b["arms"][key_p][field] for b in blocks]
    d = [x - y for x, y in zip(c, p)]; w = sum(x > 0 for x in d); l = sum(x < 0 for x in d); t = len(d) - w - l
    m, sd = st.mean(d), st.stdev(d); se = sd / math.sqrt(len(d)); tc = tcrit(len(d) - 1)
    q = [(b["arms"][key_c].get("queries_total"), b["arms"][key_p].get("queries_total")) for b in blocks]
    out = {"set": name, "K": len(d), "cand_mean": st.mean(c), "parent_mean": st.mean(p), "mean_diff": round(m, 4),
           "dz": round(m / sd, 4), "ci95_t": [round(m - tc * se, 3), round(m + tc * se, 3)], "W/L/T": f"{w}/{l}/{t}",
           "sign_p_ties_dropped": round(sign_p(w, l), 5), "perm_p": round(perm_p(d), 5),
           "t": round(m / se, 4)}
    if all(x[0] is not None for x in q):
        out["queries_cand_total"] = sum(x[0] for x in q); out["queries_parent_total"] = sum(x[1] for x in q)
        out["queries_ratio"] = round(out["queries_cand_total"] / out["queries_parent_total"], 3)
        out["discoveries_per_100_queries"] = {"cand": round(100 * sum(c) / out["queries_cand_total"], 3), "parent": round(100 * sum(p) / out["queries_parent_total"], 3)}
    return out
pr = json.load(open(A + "/raw_results/primary_blocks.json"))["blocks"]
ho = json.load(open(A + "/raw_results/heldout_blocks.json"))["blocks"]
rp = json.load(open(A + "/replications/fresh_seed_replication.json"))["blocks"]
res = [summarize("primary", pr), summarize("held_out", ho), summarize("replication", rp)]
if "g147_parent_2x" in pr[0]["arms"]: res.append(summarize("primary_vs_2x_parent", pr, key_p="g147_parent_2x"))
else: res.append({"arms_in_primary": list(pr[0]["arms"])})
print(json.dumps(res, indent=1))
print("sign 11W/4L:", round(sign_p(11, 4), 5), " 11W/4L/1T ties counted half:", round(sum(math.comb(16,k) for k in range(12,17))/2**16 + 0.5*math.comb(16,11)/2**16, 5))
print("--- efficiency (E145 reward incl. query cost) ---")
for nm, bl in (("primary", pr), ("held_out", ho), ("replication", rp)):
    print(json.dumps(summarize(nm + "_efficiency", bl, field="efficiency_mean")))
print(json.dumps(summarize("primary_vs_2x", pr, key_p="g147_2x_compute")))
print(json.dumps(summarize("primary_vs_2x_eff", pr, key_p="g147_2x_compute", field="efficiency_mean")))
b=pr[0]["arms"]; print({k:{f:b[k].get(f) for f in ("verified_discoveries","queries_total","early_stop_errors","brier","hyp_evals_per_discovery")} for k in b})
