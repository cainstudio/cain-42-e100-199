def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, "diag", g["diag_n"]) if g["diag_n"] > 0 else None
    n_t = int(round(g["n_prop"] * g["frac_targeted"])) if diag else 0
    props = api.targeted(diag["id"])[:n_t] if n_t else []
    pool = [api.jitter(parent, g["sigma"], genes=True, p_gene=g["p_gene"]) for _ in range(4 * g["n_prop"])]
    while len(props) < g["n_prop"] and pool:
        best_i = max(range(len(pool)), key=lambda i: min([api.dist(pool[i], q) for q in props] or [0.0]))
        props.append(pool.pop(best_i))
    cands = props + [parent]
    pidx = len(cands) - 1
    alive, scores = list(range(len(cands))), {i: [] for i in range(len(cands))}
    stages, keep = (g["s1"], g["s2"], g["s3"]), (g["keep1"], g["keep2"], 0.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        if k == 0 and g["early_abort"] > 0:
            ref = means[pidx]
            if max(v for i, v in means.items() if i != pidx) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        nk = 2 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    finalists = [i for i in alive if i != pidx] or alive
    pc = api.score(parent, "conf", 0, g["conf_n"])
    best_gain, best = None, None
    for i in finalists:
        bc = api.score(cands[i], "conf", 0, g["conf_n"])
        gain = (sum(bc) - sum(pc)) / g["conf_n"]
        if best_gain is None or gain > best_gain:
            best_gain, best = gain, i
    sub = best_gain is not None and best_gain > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
