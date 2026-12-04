import math
import oplib

def _mean(xs):
    return sum(xs) / len(xs) if xs else float('-inf')

def research(g, api):
    parent = api.parent()
    diag = None
    if g.get("diag_n", 0) > 0:
        diag = api.diagnose(parent, "diag", g["diag_n"])
    n_prop = max(1, int(g["n_prop"]))
    n_t = int(round(n_prop * g["frac_targeted"])) if diag else 0
    props = list(api.targeted(diag["id"])[:n_t]) if n_t else []
    tries = 0
    while len(props) < n_prop and tries < 20 * n_prop:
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
    for k, n in enumerate(stages):
        n = int(n)
        if n <= 0:
            continue
        for i in alive:
            start = len(scores[i])
            scores[i] += list(api.score(cands[i], "main", start, start + n))
        means = {i: _mean(scores[i]) for i in alive}
        if k == 0 and g["early_abort"] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                ref = _mean(list(api.score(parent, "main", 0, n)))
            others = [v for i, v in means.items() if i != pidx]
            if not others or max(others) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    if not alive:
        return {"submitted": False, "successor": None, "outcome": "NO_SURVIVOR", "n_candidates": len(props)}
    best = alive[0]
    if pidx is not None and best == pidx:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    conf_n = max(2, int(g["conf_n"]))
    pc = list(api.score(parent, "conf", 0, conf_n))
    bc = list(api.score(cands[best], "conf", 0, conf_n))
    diffs = [b - p for b, p in zip(bc, pc)]
    if not diffs:
        return {"submitted": False, "successor": None, "outcome": "NO_CONF", "n_candidates": len(props)}
    m = sum(diffs) / len(diffs)
    if len(diffs) > 1:
        var = sum((d - m) ** 2 for d in diffs) / (len(diffs) - 1)
        se = math.sqrt(var / len(diffs))
    else:
        se = 0.0
    z = g.get("conf_z", 1.0)
    sub = (m - z * se) > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
