import math
import statistics

def _lcb(xs):
    n = len(xs)
    if n < 2:
        return -1e9
    m = statistics.mean(xs)
    s = statistics.stdev(xs)
    return m - 1.645 * s / math.sqrt(n)

def _left(api):
    return api.budget()["left"]

def research(g, api):
    parent = api.parent()
    cands = [api.jitter(parent, 0.1) for _ in range(6)]
    if _left(api) < 60:
        return {"submitted": False, "successor": None, "outcome": "BUDGET_LOW", "n_candidates": len(cands)}
    stage1 = []
    for c in cands:
        if _left(api) < 10:
            break
        s = api.score(c, "diag", 0, 10)
        stage1.append((statistics.mean(s), c))
    stage1.sort(key=lambda t: -t[0])
    stage2 = []
    for _, c in stage1[:4]:
        if _left(api) < 20:
            break
        s = api.score(c, "diag", 10, 30)
        stage2.append((statistics.mean(s), c))
    stage2.sort(key=lambda t: -t[0])
    survivors = [c for _, c in stage2[:2]]
    if not survivors or _left(api) < 40:
        return {"submitted": False, "successor": None, "outcome": "NO_SURVIVORS", "n_candidates": len(cands)}
    base = api.score(parent, "main", 0, 20)
    passed = []
    for c in survivors:
        if _left(api) < 20 + 20:
            break
        s = api.score(c, "main", 0, 20)
        diffs = [a - b for a, b in zip(s, base)]
        if _lcb(diffs) > 0:
            passed.append((statistics.mean(diffs), c))
    if not passed:
        return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": len(cands)}
    passed.sort(key=lambda t: -t[0])
    best = passed[0][1]
    if _left(api) < 40:
        return {"submitted": False, "successor": None, "outcome": "BUDGET_LOW", "n_candidates": len(cands)}
    conf_base = api.score(parent, "conf", 0, 20)
    conf_new = api.score(best, "conf", 0, 20)
    conf_diffs = [a - b for a, b in zip(conf_new, conf_base)]
    if _lcb(conf_diffs) > 0:
        return {"submitted": True, "successor": best, "outcome": "PROMOTED", "n_candidates": len(cands)}
    return {"submitted": False, "successor": None, "outcome": "CONF_REJECTED", "n_candidates": len(cands)}
