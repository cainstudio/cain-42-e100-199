def research(g, api):
    import random, math
    parent = api.parent()
    n_prop = 8
    sigma = 0.3
    cands = []
    try:
        d = api.diagnose(parent, 'main', 20)
        cands.extend(api.targeted(d['id'], parent))
    except Exception:
        pass
    k = max(1, (3 * n_prop) // 2)
    pool = [api.jitter(parent, sigma / 2) for _ in range(k)] + [api.jitter(parent, sigma) for _ in range(k)]
    chosen = []
    if pool:
        chosen.append(pool.pop(0))
    while pool and len(chosen) < n_prop:
        best_i = max(range(len(pool)), key=lambda i: min(api.dist(pool[i], c) for c in chosen))
        chosen.append(pool.pop(best_i))
    cands.extend(chosen)
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'no candidates', 'n_candidates': 0}
    alive = list(range(len(cands)))
    hist = {i: [] for i in alive}
    t0, width = 0, 16
    while len(alive) > 1 and api.budget()['left'] > 2 * width * len(alive) + 128:
        for i in alive:
            hist[i].extend(api.score(cands[i], 'main', t0, t0 + width))
        t0 += width
        width *= 2
        ranked = sorted(alive, key=lambda i: -(sum(hist[i]) / max(1, len(hist[i]))))
        alive = ranked[:max(1, len(ranked) // 2)]
    best = alive[0]
    w = cands[best]
    def paired(a, b):
        n = min(len(a), len(b))
        if n < 2:
            return -1e9, 0.0
        diffs = [b[i] - a[i] for i in range(n)]
        m = sum(diffs) / n
        var = sum((x - m) ** 2 for x in diffs) / (n - 1)
        se = math.sqrt(var / n) if var > 0 else 1e-9
        return m, m / se
    if api.budget()['left'] < 128:
        return {'submitted': False, 'successor': None, 'outcome': 'budget reserve too small for confirmation', 'n_candidates': len(cands)}
    try:
        pa1 = api.score(parent, 'conf', 0, 32)
        pc1 = api.score(w, 'conf', 0, 32)
        pa2 = api.score(parent, 'conf', 32, 64)
        pc2 = api.score(w, 'conf', 32, 64)
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget exhausted before confirmation', 'n_candidates': len(cands)}
    m1, z1 = paired(pa1, pc1)
    m2, z2 = paired(pa2, pc2)
    m, z = paired(pa1 + pa2, pc1 + pc2)
    if m > 0.02 and z >= 2.0 and m1 > 0 and m2 > 0:
        return {'submitted': True, 'successor': w, 'outcome': 'confirmed', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'not confirmed', 'n_candidates': len(cands)}
