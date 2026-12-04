def research(g, api):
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
    n_conf = g["conf_n"]
    pc = list(api.score(parent, "conf", 0, n_conf))
    bc = list(api.score(cands[best], "conf", 0, n_conf))
    d = [b - p for b, p in zip(bc, pc)]
    def lcb(dd):
        m = sum(dd) / len(dd)
        v = sum((x - m) ** 2 for x in dd) / max(1, len(dd) - 1)
        return m - 1.645 * math.sqrt(v / len(dd)), m
    lb, gain = lcb(d)
    margin = g["accept_margin"]
    if gain > margin and lb <= margin and api.budget()["left"] >= n_conf // 2:
        extra = min(n_conf, api.budget()["left"] // 2)
        if extra > 0:
            pc += list(api.score(parent, "conf", n_conf, n_conf + extra))
            bc += list(api.score(cands[best], "conf", n_conf, n_conf + extra))
            d = [b - p for b, p in zip(bc, pc)]
            lb, gain = lcb(d)
    sub = gain > margin and lb > margin
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
