def research(g, api):
    import math, statistics
    parent = api.parent()
    accept_margin = 0.01
    z_thresh = 1.645
    n_screen = 30
    n_conf = 60
    diag = api.diagnose(parent, "main", 20)
    pool_c = []
    try:
        pool_c.extend(api.targeted(diag["id"], parent))
    except Exception:
        pass
    for _ in range(6):
        pool_c.append(api.jitter(parent, 0.15, True, 0.35))
    base_mean = statistics.mean(api.score(parent, "main", 0, n_screen))
    best, best_gain = None, -1e9
    for c in pool_c:
        if api.budget()["left"] < n_screen + 2 * n_conf + 10:
            break
        g_val = statistics.mean(api.score(c, "main", 0, n_screen)) - base_mean
        if g_val > best_gain:
            best, best_gain = c, g_val
    if best is None or best_gain <= accept_margin:
        return {"submitted": False, "successor": None, "outcome": "NO_CANDIDATE", "n_candidates": len(pool_c)}
    conf_p = api.score(parent, "conf", 0, n_conf)
    conf_c = api.score(best, "conf", 0, n_conf)
    diffs = [x - y for x, y in zip(conf_c, conf_p)]
    m = statistics.mean(diffs)
    sd = statistics.pstdev(diffs) or 1e-9
    z = m / (sd / math.sqrt(len(diffs)))
    if m > accept_margin and z > z_thresh:
        return {"submitted": True, "successor": best, "outcome": "CONFIRMED", "n_candidates": len(pool_c)}
    return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(pool_c)}
