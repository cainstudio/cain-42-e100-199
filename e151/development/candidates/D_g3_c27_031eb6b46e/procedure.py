"""G1 research procedure: screening as in G0, with variance-aware confirmation and borderline sequential extension."""

import math


def _stat(d):
    n = len(d)
    m = sum(d) / n
    var = sum((x - m) ** 2 for x in d) / max(1, n - 1)
    return m, math.sqrt(var / n)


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
    if not cands:
        return {"submitted": False, "successor": None, "outcome": "NO_CANDIDATES", "n_candidates": 0}
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    keep = (g["keep1"], g["keep2"])
    for k, n in enumerate((g["s1"], g["s2"], g["s3"])):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / len(scores[i]) for i in alive}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    conf_n = g["conf_n"]
    lo = g["accept_margin"]
    z = g.get("z", 1.0)
    ext = g.get("ext_n", conf_n // 2)
    pc = api.score(parent, "conf", 0, conf_n)
    bc = api.score(cands[best], "conf", 0, conf_n)
    d = [b - p for b, p in zip(bc, pc)]
    m, se = _stat(d)
    if ext > 0 and abs(m - lo) < 2 * se and api.budget()["left"] >= 2 * ext:
        pc2 = api.score(parent, "conf", conf_n, conf_n + ext)
        bc2 = api.score(cands[best], "conf", conf_n, conf_n + ext)
        d += [b - p for b, p in zip(bc2, pc2)]
        m, se = _stat(d)
    sub = (m - lo) > z * se
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
