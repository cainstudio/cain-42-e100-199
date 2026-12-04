"""G2 research procedure: alternating jitter band plus paired lower-confidence-bound confirmation."""
import math


def mech_sigma_schedule(sigma, tries):
    """Alternate full and half-width jitter bands to favour local mutants."""
    return sigma * (0.5 if tries % 2 == 0 else 1.0)


def mech_paired_lcb(pc, bc):
    """Return paired mean gain and its standard error over confirmation tasks."""
    n = min(len(pc), len(bc))
    if n == 0:
        return None, None
    diffs = [b - p for b, p in zip(bc[:n], pc[:n])]
    gain = sum(diffs) / n
    if n > 1:
        var = sum((d - gain) ** 2 for d in diffs) / (n - 1)
        se = math.sqrt(var / n)
    else:
        se = float("inf")
    return gain, se


def research(g, api):
    parent = api.parent()
    diag = None
    if g["diag_n"] > 0:
        diag = api.diagnose(parent, "diag", g["diag_n"])
    n_t = int(round(g["n_prop"] * g["frac_targeted"])) if diag else 0
    props = list(api.targeted(diag["id"])[:n_t]) if n_t else []
    tries = 0
    while len(props) < g["n_prop"] and tries < 20 * g["n_prop"]:
        tries += 1
        s = mech_sigma_schedule(g["sigma"], tries)
        c = api.jitter(parent, s, genes=True, p_gene=g["p_gene"])
        if g["diversity"] and any(api.dist(c, q) < g["diversity"] for q in props):
            continue
        props.append(c)
    cands = props + ([parent] if g["preserve_parent"] else [])
    if not cands:
        return {"submitted": False, "successor": None, "outcome": "NO_CANDIDATES", "n_candidates": 0}
    alive = list(range(len(cands)))
    scores = {i: [] for i in range(len(cands))}
    stages = (g["s1"], g["s2"], g["s3"])
    keep = (g["keep1"], g["keep2"], 0.0)
    pidx = len(cands) - 1 if g["preserve_parent"] else None
    parent_s1 = None
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / len(scores[i]) for i in alive}
        if k == 0 and g["early_abort"] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                parent_s1 = sum(api.score(parent, "main", 0, n)) / n
                ref = parent_s1
            others = [v for i, v in means.items() if i != pidx]
            if not others or max(others) < ref + g["early_abort"]:
                return {"submitted": False, "successor": None, "outcome": "EARLY_ABORT", "n_candidates": len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {"submitted": False, "successor": None, "outcome": "PARENT_WON_SCREEN", "n_candidates": len(props)}
    pc = api.score(parent, "conf", 0, g["conf_n"])
    bc = api.score(cands[best], "conf", 0, g["conf_n"])
    gain, se = mech_paired_lcb(pc, bc)
    if gain is None:
        return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(props)}
    z = g.get("conf_z", 1.0)
    sub = (gain - z * se) > g["accept_margin"]
    return {"submitted": sub, "successor": cands[best] if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
