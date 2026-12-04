import math
import statistics

def lcb_score(u, kappa=0.5):
    n = len(u)
    if n == 0:
        return -math.inf
    m = statistics.fmean(u)
    if n < 2:
        return m
    se = statistics.stdev(u) / math.sqrt(n)
    return m - kappa * se

def research(g, api):
    kappa = 0.5
    parent = api.parent()
    cands = [parent]
    try:
        d = api.diagnose(parent, 'main', 16)
        cands += list(api.targeted(d['id'], parent))
    except Exception:
        pass
    for _ in range(6):
        cands.append(api.jitter(parent, 0.1))
    scores = {i: [] for i in range(len(cands))}
    alive = list(range(len(cands)))
    start = 0
    batch = 8
    while len(alive) > 1:
        if api.budget()['left'] < len(alive) * batch:
            break
        for i in alive:
            scores[i] += list(api.score(cands[i], 'main', start, start + batch))
        start += batch
        alive.sort(key=lambda i: lcb_score(scores[i], kappa), reverse=True)
        alive = alive[:max(1, len(alive) // 2)]
    best = alive[0]
    if best == 0 or api.budget()['left'] < 32:
        return {'submitted': False, 'successor': None, 'outcome': 'no_confirm', 'n_candidates': len(cands)}
    c_best = list(api.score(cands[best], 'conf', 0, 16))
    c_par = list(api.score(parent, 'conf', 0, 16))
    if lcb_score(c_best, kappa) > statistics.fmean(c_par):
        return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'not_confirmed', 'n_candidates': len(cands)}
