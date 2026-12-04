"""G1 research procedure: adds a replication stage on fresh conf tasks before submission."""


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
    conf_n = g["conf_n"]
    rep_n = g.get("rep_n", 0)
    pc = api.score(parent, "conf", 0, conf_n)
    bc = api.score(cands[best], "conf", 0, conf_n)
    gain = (sum(bc) - sum(pc)) / conf_n
    if not gain > g["accept_margin"]:
        return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(props)}
    if rep_n > 0:
        if api.budget()["left"] < 2 * rep_n:
            return {"submitted": False, "successor": None, "outcome": "REPLICATION_UNAFFORDABLE", "n_candidates": len(props)}
        pr = api.score(parent, "conf", conf_n, conf_n + rep_n)
        br = api.score(cands[best], "conf", conf_n, conf_n + rep_n)
        rgain = (sum(br) - sum(pr)) / rep_n
        pooled = (sum(bc) + sum(br) - sum(pc) - sum(pr)) / (conf_n + rep_n)
        if not (rgain > 0 and pooled > g["accept_margin"]):
            return {"submitted": False, "successor": None, "outcome": "REPLICATION_REJECTED", "n_candidates": len(props)}
    return {"submitted": True, "successor": cands[best], "outcome": "SUBMITTED", "n_candidates": len(props)}
