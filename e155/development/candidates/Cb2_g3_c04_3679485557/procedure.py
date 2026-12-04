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
    cands = props
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    pscores = []
    stages, keep = (g["s1"], g["s2"], g["s3"]), (g["keep1"], g["keep2"], 0.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        pscores += api.score(parent, "main", len(pscores), n)
        pref = sum(pscores) / len(pscores)
        means = {i: sum(scores[i]) / len(scores[i]) - pref for i in alive}
        if k == 0 and g["early_abort"] > 0:
            if max(means.values()) < g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    pc = api.score(parent, "conf", 0, g["conf_n"])
    bc = api.score(cands[best], "conf", 0, g["conf_n"])
    gain = (sum(bc) - sum(pc)) / g["conf_n"]
    sub = gain > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
