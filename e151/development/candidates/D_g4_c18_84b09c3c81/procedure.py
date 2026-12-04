"""G1 research procedure: diversity-aware shortlist with variance-aware confirmation."""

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
    alive, scores = list(range(len(cands))), {i: [] for i in range(len(cands))}
    stages, keep = (g["s1"], g["s2"], g["s3"]), (g["keep1"], g["keep2"], 0.0)
    parent_s1 = None
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], "main", len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    finals = alive
    shortlist = [finals[0]]
    for i in finals[1:]:
        if len(shortlist) >= 2:
            break
        if all(api.dist(cands[i], cands[j]) >= g.get("short_div", 0.2) for j in shortlist):
            shortlist.append(i)
    pc = api.score(parent, "conf", 0, g["conf_n"])
    best_gain, best_c = None, None
    for i in shortlist:
        if api.budget()["left"] < g["conf_n"]:
            break
        bc = api.score(cands[i], "conf", 0, g["conf_n"])
        diffs = [b - p for b, p in zip(bc, pc)]
        m = sum(diffs) / len(diffs)
        sd = (sum((d - m) ** 2 for d in diffs) / max(1, len(diffs) - 1)) ** 0.5
        se = sd / (len(diffs) ** 0.5)
        lcb = m - 1.0 * se
        if best_gain is None or lcb > best_gain:
            best_gain, best_c = lcb, cands[i]
    if best_c is None or best_gain is None:
        return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(props)}
    sub = best_gain > g["accept_margin"]
    return {"submitted": sub, "successor": best_c if sub else None,
            "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
