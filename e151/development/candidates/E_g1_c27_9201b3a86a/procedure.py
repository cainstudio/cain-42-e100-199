import math
import statistics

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
    z = g.get("z", 1.645)
    block = g.get("conf_block", 32)
    min_n = g.get("conf_min", 32)
    pa, ba = [], []
    while len(ba) < g["conf_n"]:
        m = min(block, g["conf_n"] - len(ba))
        if api.budget()["left"] < 2 * m:
            return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_BUDGET_STOP", "n_candidates": len(props)}
        ba += api.score(cands[best], "conf", len(ba), len(ba) + m)
        pa += api.score(parent, "conf", len(pa), len(pa) + m)
        d = [b - a for a, b in zip(pa, ba)]
        n = len(d)
        if n < min_n:
            continue
        mu = sum(d) / n
        sd = statistics.stdev(d) if n > 1 else 1.0
        se = sd / math.sqrt(n)
        if mu - z * se > g["accept_margin"]:
            return {"submitted": True, "successor": cands[best], "outcome": "SUBMITTED", "n_candidates": len(props)}
        if mu + z * se < g["accept_margin"]:
            return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(props)}
    return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(props)}
