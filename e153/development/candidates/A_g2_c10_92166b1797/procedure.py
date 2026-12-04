import math
def research(g, api):
    parent = api.parent()
    pool = [api.jitter(parent, 0.2) for _ in range(9)] + [api.jitter(parent, 0.35) for _ in range(3)] + [api.jitter(parent, 0.1, genes=False) for _ in range(4)]
    cands = [parent]
    while len(cands) < 7 and pool:
        bi = max(range(len(pool)), key=lambda i: min(api.dist(pool[i], c) for c in cands))
        cands.append(pool.pop(bi))
    us = {}
    try:
        for i, c in enumerate(cands):
            if api.budget()['left'] < 10:
                break
            us[i] = list(api.score(c, 'main', 0, 10))
    except Exception:
        pass
    if len(us) < 2:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    mean = lambda xs: sum(xs) / len(xs)
    ranked = sorted(us, key=lambda i: mean(us[i]), reverse=True)
    base = mean(us[0]) if 0 in us else -1e9
    keep = [i for i in ranked if i != 0 and mean(us[i]) > base + 0.005][:2]
    if not keep:
        return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
    try:
        for i in keep:
            if api.budget()['left'] < 14:
                break
            us[i] += list(api.score(cands[i], 'main', 10, 24))
    except Exception:
        pass
    best = max(keep, key=lambda i: mean(us[i]))
    if api.budget()['left'] < 48:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    try:
        pu = list(api.score(parent, 'conf', 0, 24))
        cu = list(api.score(cands[best], 'conf', 0, 24))
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    d = [a - b for a, b in zip(cu, pu)]
    m = mean(d)
    var = sum((x - m) ** 2 for x in d) / max(1, len(d) - 1)
    t = m / (math.sqrt(var / len(d)) + 1e-9)
    if m > 0.01 and t > 2.0:
        return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
