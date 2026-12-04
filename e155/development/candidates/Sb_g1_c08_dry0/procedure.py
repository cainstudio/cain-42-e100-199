def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, "diag", g["diag_n"]) if g["diag_n"] > 0 else None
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
    pidx = len(cands) - 1 if g["preserve_parent"] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in range(len(cands))}
    stages = (g["s1"], g["s2"], g["s3"])
    parent_s1 = None
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / len(scores[i]) for i in alive}
        if k == 0 and g["early_abort"] > 0:
            parent_s1 = parent_s1 if pidx is not None else sum(api.score(parent, "main", 0, n)) / n
            ref = means[pidx] if pidx is not None else parent_s1
            if max(v for i, v in means.items() if i != pidx) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        leader = max(alive, key=lambda i: (means[i], -i))
        def se(i):
            s = scores[i]
            m = means[i]
            v = sum((x - m) ** 2 for x in s) / max(1, len(s) - 1)
            return math.sqrt(v / len(s))
        bound = means[leader] - g.get("race_z", 1.0) * (se(leader) + 0.0)
        racing = [i for i in alive if i == leader or means[i] + g.get("race_z", 1.0) * se(i) >= bound]
        nk = 1 if k == 2 else max(1, int(round(len(alive) * g["keep1" if k == 0 else "keep2"])))
        racing = sorted(racing, key=lambda i: (-means[i], i))[:nk]
        alive = racing if racing else [leader]
    best = max(alive, key=lambda i: (sum(scores[i]) / len(scores[i]), -i))
    if pidx is not None and best == pidx:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    pc = api.score(parent, "conf", 0, g["conf_n"])
    bc = api.score(cands[best], "conf", 0, g["conf_n"])
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / g["conf_n"]
    dm = gain
    dv = sum((d - dm) ** 2 for d in diffs) / max(1, len(diffs) - 1)
    dse = math.sqrt(dv / len(diffs)) if diffs else 0.0
    sub = gain > g["accept_margin"] and gain > g.get("conf_z", 1.0) * dse
    return {"submitted": sub, "successor": cands[best] if sub else None, "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}