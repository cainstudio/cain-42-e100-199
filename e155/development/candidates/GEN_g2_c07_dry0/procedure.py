def research(g, api):
    import math
    parent = api.parent()
    diag = None
    if g["diag_n"] > 0:
        diag = api.diagnose(parent, "diag", g["diag_n"])
    n_t = int(round(g["n_prop"] * g["frac_targeted"])) if diag else 0
    props = api.targeted(diag["id"])[:n_t] if n_t else []
    tries = 0
    while len(props) < g["n_prop"] and tries < 20 * g["n_prop"]:
        tries += 1
        c = api.jitter(parent, g["sigma"], genes=True, p_gene=g["p_gene"])
        if g["diversity"] and any(api.dist(c, q) < g["diversity"] for q in props):
            continue
        props.append(c)
    cands = props + ([parent] if g["preserve_parent"] else [])
    alive, scores = list(range(len(cands))), {i: [] for i in range(len(cands))}
    stages = (g["s1"], g["s2"], g["s3"])
    pidx = len(cands) - 1 if g["preserve_parent"] else None
    parent_s1 = None
    z = g.get("race_z", 1.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / len(scores[i]) for i in alive}
        if k == 0 and g["early_abort"] > 0:
            parent_s1 = parent_s1 if pidx is not None else sum(api.score(parent, "main", 0, n)) / n
            ref = means[pidx] if pidx is not None else parent_s1
            if max(v for i, v in means.items() if i != pidx) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        def se(i):
            s = scores[i]
            if len(s) < 2:
                return 0.0
            m = means[i]
            return math.sqrt(sum((x - m) ** 2 for x in s) / (len(s) - 1) / len(s))
        if k < 2:
            best_i = max(alive, key=lambda i: (means[i], -i))
            lo_best = means[best_i] - z * se(best_i)
            racing = [i for i in alive if means[i] + z * se(i) >= lo_best or i == best_i]
            ranked = sorted(racing, key=lambda i: (-means[i], i))
            nk = max(1, int(round(len(ranked) * g["keep1" if k == 0 else "keep2"])))
            alive = ranked[:max(nk, 1)]
        else:
            alive = sorted(alive, key=lambda i: (-means[i], i))[:1]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    pc = api.score(parent, "conf", 0, g["conf_n"])
    bc = api.score(cands[best], "conf", 0, g["conf_n"])
    gain = (sum(bc) - sum(pc)) / g["conf_n"]
    sub = gain > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best] if sub else None, "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}