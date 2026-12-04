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
    while len(alive) > 1 and api.budget()['left'] > 2 * width * len(alive):
        for i in alive:
            hist[i].extend(api.score(cands[i], 'main', t0, t0 + width))
        t0 += width
        width *= 2
        ranked = sorted(alive, key=lambda i: -(sum(hist[i]) / max(1, len(hist[i]))))
        alive = ranked[:max(1, len(ranked) // 2)]
    best = alive[0]
    w = cands[best]
    diffs = []
    try:
        for s, e in [(0, 32), (32, 64)]:
            pa = api.score(parent, 'conf', s, e)
            pc = api.score(w, 'conf', s, e)
            seg = [pc[i] - pa[i] for i in range(min(len(pa), len(pc)))]
            if not seg or sum(seg) / len(seg) <= 0:
                return {'submitted': False, 'successor': None, 'outcome': 'not confirmed', 'n_candidates': len(cands)}
            diffs.extend(seg)
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget exhausted before confirmation', 'n_candidates': len(cands)}
    n = len(diffs)
    if n < 2:
        return {'submitted': False, 'successor': None, 'outcome': 'not confirmed', 'n_candidates': len(cands)}
    m = sum(diffs) / n
    var = sum((x - m) ** 2 for x in diffs) / (n - 1)
    se = math.sqrt(var / n) if var > 0 else 1e-9
    z = m / se
    if m > 0.01 and z >= 2.0:
        return {'submitted': True, 'successor': w, 'outcome': 'confirmed', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'not confirmed', 'n_candidates': len(cands)}
