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
    half = max(1, g["conf_n"] // 2)
    pc1 = api.score(parent, "conf", 0, half)
    bc1 = api.score(cands[best], "conf", 0, half)
    pc2 = api.score(parent, "conf", half, 2 * half)
    bc2 = api.score(cands[best], "conf", half, 2 * half)
    d1 = sum(bc1) / half - sum(pc1) / half
    d2 = sum(bc2) / half - sum(pc2) / half
    diffs = [a - b for a, b in zip(bc1 + bc2, pc1 + pc2)]
    m = sum(diffs) / len(diffs)
    sd = math.sqrt(sum((x - m) ** 2 for x in diffs) / max(1, len(diffs) - 1))
    se = sd / math.sqrt(len(diffs)) if len(diffs) > 1 else 0.0
    sub = d1 > g["accept_margin"] and d2 > g["accept_margin"] and m > g["accept_margin"] + 1.0 * se
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
