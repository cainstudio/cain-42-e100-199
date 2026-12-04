import math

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
    block = g.get("conf_block", 32)
    z = g.get("conf_z", 1.645)
    m = g["accept_margin"]
    pc, bc = [], []
    sub, outcome = False, "CONFIRMATION_REJECTED"
    while len(pc) < g["conf_n"]:
        s, e = len(pc), min(g["conf_n"], len(pc) + block)
        pc += api.score(parent, "conf", s, e)
        bc += api.score(cands[best], "conf", s, e)
        d = [b - p for b, p in zip(bc, pc)]
        n = len(d)
        mu = sum(d) / n
        var = sum((x - mu) ** 2 for x in d) / (n - 1) if n > 1 else 1.0
        half = z * math.sqrt(var / n)
        if mu - half > m:
            sub, outcome = True, "SUBMITTED"
            break
        if mu + half <= m:
            break
    return {"submitted": sub, "successor": cands[best] if sub else None, "outcome": outcome, "n_candidates": len(props)}
