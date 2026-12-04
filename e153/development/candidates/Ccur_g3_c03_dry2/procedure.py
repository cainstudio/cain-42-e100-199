import math
try:
    import oplib
    _MFP = oplib.mech_farthest_pool
except Exception:
    _MFP = None

def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, "diag", g["diag_n"]) if g["diag_n"] > 0 else None
    n_t = int(round(g["n_prop"] * g["frac_targeted"])) if diag else 0
    props = list(api.targeted(diag["id"])[:n_t]) if n_t else []
    if _MFP is not None and props:
        props = list(_MFP(g, api, parent, props))
    cands = props + ([parent] if g["preserve_parent"] else [])
    if not cands:
        return {"submitted": False, "successor": None, "outcome": "NO_CANDIDATES", "n_candidates": 0}
    pidx = len(cands) - 1 if g["preserve_parent"] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    stages = (g["s1"], g["s2"], g["s3"])
    keep = (g["keep1"], g["keep2"], 0.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        if k == 0 and g["early_abort"] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                ref = sum(api.score(parent, "main", 0, n)) / n
            others = [v for i, v in means.items() if i != pidx]
            if others and max(others) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    n0 = g["conf_n"]
    pc = list(api.score(parent, "conf", 0, n0))
    bc = list(api.score(cands[best], "conf", 0, n0))
    m = min(len(pc), len(bc))
    if m == 0:
        return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(props)}
    diffs = [bc[j] - pc[j] for j in range(m)]
    mu = sum(diffs) / m
    var = sum((d - mu) ** 2 for d in diffs) / max(1, m - 1)
    se = math.sqrt(var / m)
    lcb = mu - g.get("z", 1.0) * se
    sub = lcb > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best] if sub else None, "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
