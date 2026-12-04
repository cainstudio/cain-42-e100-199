import math, statistics
def research(api, g=None):
    g = dict(g or {})
    n_cand = int(g.get("n_cand", 8))
    screen_n = int(g.get("screen_n", 20))
    conf_n = int(g.get("conf_n", 30))
    conf_extra = int(g.get("conf_extra", 0))
    margin = float(g.get("accept_margin", 0.0))
    sigma = float(g.get("sigma", 0.1))
    parent = api.parent()
    props = [api.jitter(parent, sigma) for _ in range(n_cand)]
    need = screen_n * (len(props) + 1) + conf_n * 2
    if api.budget()["left"] < need:
        return {"submitted": False, "successor": None, "outcome": "BUDGET_LOW", "n_candidates": len(props)}
    pr = api.score(parent, "main", 0, screen_n)
    pm = sum(pr) / len(pr)
    best, best_m = None, -float("inf")
    for c in props:
        s = api.score(c, "main", 0, screen_n)
        mm = sum(s) / len(s) - pm
        if mm > best_m:
            best, best_m = c, mm
    if best is None or best_m <= 0:
        return {"submitted": False, "successor": None, "outcome": "NO_CANDIDATE", "n_candidates": len(props)}
    pc = api.score(parent, "conf", 0, conf_n)
    bc = api.score(best, "conf", 0, conf_n)
    d = [b - p for b, p in zip(bc, pc)]
    m = sum(d) / len(d)
    se = (statistics.pstdev(d) / math.sqrt(len(d))) if len(d) > 1 else 0.0
    if conf_extra > 0 and margin < m <= margin + se and api.budget()["left"] >= 2 * conf_extra:
        pc2 = api.score(parent, "conf", conf_n, conf_n + conf_extra)
        bc2 = api.score(best, "conf", conf_n, conf_n + conf_extra)
        d = d + [b - p for b, p in zip(bc2, pc2)]
        m = sum(d) / len(d)
    sub = m > margin
    return {"submitted": sub, "successor": best if sub else None, "outcome": "SUBMITTED" if sub else "CONFIRMATION_REJECTED", "n_candidates": len(props)}
