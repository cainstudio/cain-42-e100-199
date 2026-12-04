def research(g, api):
    import math, random
    rng = random.Random(1)
    parent = api.parent()
    diag = api.diagnose(parent, 'main', 20)
    pool_c = [parent] + list(api.targeted(diag['id'], parent))
    while len(pool_c) < 12:
        pool_c.append(api.jitter(parent, 0.15, True, 0.35))
    cands = pool_c[:12]
    scores = {i: [] for i in range(len(cands))}
    alive = list(range(len(cands)))
    pos = [0]
    n_per = 8
    conf_n = 12
    accept_margin = 0.02
    k = 0
    def mean(xs):
        return sum(xs) / len(xs) if xs else float('-inf')
    while len(alive) > 2:
        need = n_per * len(alive)
        if api.budget()['left'] < need + 3 * conf_n + 1:
            break
        start, end = pos[0], pos[0] + n_per
        for i in alive:
            scores[i] += list(api.score(cands[i], 'main', start, end))
        pos[0] = end
        alive = sorted(alive, key=lambda i: -mean(scores[i]))
        keep = 2 if k == 2 else max(2, len(alive) // 2)
        alive = alive[:keep]
        k += 1
    ranked = sorted(alive, key=lambda i: -mean(scores[i]))
    best = ranked[0] if ranked else 0
    second = ranked[1] if len(ranked) > 1 else None
    if api.budget()['left'] < conf_n + 1:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exhausted', 'n_candidates': len(cands)}
    parent_conf = list(api.score(parent, 'conf', 0, conf_n))
    best_conf = list(api.score(cands[best], 'conf', 0, conf_n))
    gains = [(mean(best_conf) - mean(parent_conf), best)]
    if second is not None and api.budget()['left'] >= conf_n:
        second_conf = list(api.score(cands[second], 'conf', 0, conf_n))
        gains.append((mean(second_conf) - mean(parent_conf), second))
    gain, idx = max(gains, key=lambda g: g[0])
    if gain > accept_margin:
        return {'submitted': True, 'successor': cands[idx], 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_gain', 'n_candidates': len(cands)}
