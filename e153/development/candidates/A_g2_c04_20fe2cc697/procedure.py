import math
def research(g, api):
    parent = api.parent()
    sig = [0.1, 0.1, 0.1, 0.3, 0.3, 0.3]
    cands = [parent] + [api.jitter(parent, s) for s in sig]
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
    keep = [i for i in ranked if i != 0][:2]
    try:
        for i in keep:
            if api.budget()['left'] < 14:
                break
            us[i] += list(api.score(cands[i], 'main', 10, 24))
    except Exception:
        pass
    if not keep:
        return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
    best = max(keep, key=lambda i: mean(us[i]))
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
