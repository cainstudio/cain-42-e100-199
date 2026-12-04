import math
import statistics

def research(g, api):
    parent = api.parent()
    diag = None
    if g["diag_n"] > 0:
        diag = api.diagnose(parent, "diag", g["diag_n"])
    n_t = int(round(g["n_prop"] * g["frac_targeted"])) if diag else 0
    props = []
    if diag is not None and n_t:
        props = list(api.targeted(diag["id"]) or [])[:n_t]
    tries = 0
    while len(props) < g["n_prop"] and tries < 20 * max(1, g["n_prop"]):
        tries += 1
        c = api.jitter(parent, g["sigma"], genes=True, p_gene=g["p_gene"])
        if g["diversity"] and any(api.dist(c, q) < g["diversity"] for q in props):
            continue
        props.append(c)
    cands = props + ([parent] if g["preserve_parent"] else [])
    if not cands:
        return {"submitted": False, "successor": None, "outcome": "NO_CANDIDATES", "n_candidates": 0}
    pidx = len(cands) - 1 if g["preserve_parent"] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    stages = (g["s1"], g["s2"], g["s3"])
    keep = (g["keep1"], g["keep2"], 0.0)
    parent_s1 = None
    for k, n in enumerate(stages):
        if n <= 0:
            continue
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: (sum(scores[i]) / len(scores[i])) if scores[i] else -float("inf") for i in alive}
        if k == 0 and g["early_abort"] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                pv = api.score(parent, "main", 0, n)
                parent_s1 = sum(pv) / len(pv) if pv else -float("inf")
                ref = parent_s1
            others = [v for i, v in means.items() if i != pidx]
            if others and max(others) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        nk = 2 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    if pidx is not None and pidx in alive and len(alive) == 1:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    pc = api.score(parent, "conf", 0, g["conf_n"])
    best_c, best_lcb = None, -float("inf")
    for i in alive:
        if pidx is not None and i == pidx:
            continue
        bc = api.score(cands[i], "conf", 0, g["conf_n"])
        d = [b - p for b, p in zip(bc, pc)]
        if not d:
            continue
        m = sum(d) / len(d)
        sd = statistics.pstdev(d) if len(d) > 1 else 0.0
        lcb = m - sd / math.sqrt(len(d))
        if lcb > best_lcb:
            best_c, best_lcb = i, lcb
    if best_c is None:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    sub = best_lcb > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best_c] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
