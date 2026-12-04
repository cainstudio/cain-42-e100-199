import math
def _chunk(api, c, s, e, reserve):
    if api.budget()['left'] - (e - s) < reserve:
        return None
    try:
        return list(api.score(c, 'main', s, e))
    except Exception:
        return None

def research(g, api):
    parent = api.parent()
    pool = [api.jitter(parent, 0.2) for _ in range(9)] + [api.jitter(parent, 0.35) for _ in range(3)] + [api.jitter(parent, 0.1, genes=False) for _ in range(4)]
    cands = [parent]
    while len(cands) < 7 and pool:
        bi = max(range(len(pool)), key=lambda i: min(api.dist(pool[i], c) for c in cands))
        cands.append(pool.pop(bi))
    RESERVE = 48
    mean = lambda xs: sum(xs) / len(xs)
    us = {i: [] for i in range(len(cands))}
    alive = list(range(len(cands)))
    rounds = [(0, 6, 3), (6, 14, 2), (14, 24, 1)]
    for s, e, k in rounds:
        cur = [0] + [j for j in alive if j != 0]
        for i in cur:
            r = _chunk(api, cands[i], s, e, RESERVE)
            if r is None:
                return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
            us[i] += r
        others = sorted([j for j in cur if j != 0], key=lambda j: mean(us[j]), reverse=True)
        alive = [0] + others[:k]
    finals = [j for j in alive if j != 0]
    if not finals:
        return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
    pm = mean(us[0])
    best = max(finals, key=lambda j: mean(us[j]))
    if mean(us[best]) <= pm + 0.005:
        return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
    if api.budget()['left'] < RESERVE:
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
