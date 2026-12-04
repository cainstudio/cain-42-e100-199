def research(g, api):
    import math, random
    rng = random.Random(1)
    parent = api.parent()
    diag = api.diagnose(parent, 'diag', 20)
    cands = list(api.targeted(diag['id'], parent))
    while len(cands) < 12:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    n_screen = 30
    scored = []
    for c in cands:
        if api.budget()['left'] < n_screen * 2 + 40:
            break
        try:
            u = api.score(c, 'main', 0, n_screen)
        except Exception:
            break
        scored.append((sum(u) / len(u), c))
    scored.sort(key=lambda t: -t[0])
    m = 40
    for _, c in scored[:2]:
        if api.budget()['left'] < 2 * m:
            break
        try:
            uc = api.score(c, 'conf', 0, m)
            up = api.score(parent, 'conf', 0, m)
        except Exception:
            break
        d = [x - y for x, y in zip(uc, up)]
        mu = sum(d) / m
        var = sum((z - mu) ** 2 for z in d) / (m - 1)
        se = math.sqrt(var / m)
        if mu > 0 and mu - 1.0 * se > 0:
            return {'submitted': True, 'successor': c, 'outcome': 'confirmed', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_confirmed_candidate', 'n_candidates': len(cands)}
