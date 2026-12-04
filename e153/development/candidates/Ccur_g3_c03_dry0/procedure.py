def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, "diag", g["diag_n"]) if g["diag_n"] > 0 else None
    n_t = int(round(g["n_prop"] * g["frac_targeted"])) if diag else 0
    props = api.targeted(diag["id"])[:n_t] if n_t else []
    props = mech_farthest_pool(g, api, parent, props)
    cands = props + ([parent] if g["preserve_parent"] else [])
    alive, scores = list(range(len(cands))), {i: [] for i in range(len(cands))}
    stages, keep = (g["s1"], g["s2"], g["s3"]), (g["keep1"], g["keep2"], 0.0)
    pidx = len(cands) - 1 if g["preserve_parent"] else None
    parent_s1 = None
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        if k == 0 and g["early_abort"] > 0:
            parent_s1 = parent_s1 if pidx is not None else sum(api.score(parent, "main", 0, n)) / n
            ref = means[pidx] if pidx is not None else parent_s1
            if max(v for i, v in means.items() if i != pidx) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    n0 = g["conf_n"]
    pc = list(api.score(parent, "conf", 0, n0))
    bc = list(api.score(cands[best], "conf", 0, n0))
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / n0
    if gain > 0 and gain < 2 * g["accept_margin"] and n0 < len(pc) + g.get("conf_extra", 0):
        pass
    m = len(diffs)
    mu = sum(diffs) / m
    var = sum((d - mu) ** 2 for d in diffs) / max(1, m - 1)
    se = math.sqrt(var / m)
    lcb = mu - g.get("z", 1.0) * se
    sub = lcb > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
