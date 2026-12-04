import math
import random

def mech_trust_pool(g, api, parent, props):
    over = max(1, int(g.get('oversample', 3)))
    radius = float(g.get('radius_mult', 2.0)) * g['sigma']
    pool = []
    tries = 0
    while len(pool) < over * max(1, g['n_prop'] - len(props)) and tries < 20 * g['n_prop'] * over:
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if api.dist(c, parent) <= radius:
            pool.append(c)
    if not pool:
        pool = [api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene']) for _ in range(max(1, g['n_prop']))]
    chosen = list(props)
    need = g['n_prop'] - len(chosen)
    while need > 0 and pool:
        if chosen:
            best_j = max(range(len(pool)), key=lambda j: min(api.dist(pool[j], q) for q in chosen + [parent]))
        else:
            best_j = max(range(len(pool)), key=lambda j: api.dist(pool[j], parent))
        chosen.append(pool.pop(best_j))
        need -= 1
    return chosen

def mean_util(xs):
    return sum(xs) / len(xs) if xs else float('-inf')

def research(g, api):
    g = dict(g)
    g.setdefault('sigma', 0.3)
    g.setdefault('n_prop', 4)
    g.setdefault('p_gene', 0.35)
    n_eval = max(1, int(g.get('n_eval', 16)))
    n_conf = max(1, int(g.get('n_conf', 24)))
    parent = api.parent()
    cands = mech_trust_pool(g, api, parent, [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'no_candidates', 'n_candidates': 0}
    left = api.budget()['left']
    if left < n_eval * (1 + len(cands)) + 2 * n_conf:
        return {'submitted': False, 'successor': None, 'outcome': 'insufficient_budget', 'n_candidates': len(cands)}
    base = mean_util(api.score(parent, 'main', 0, n_eval))
    scored = []
    for c in cands:
        scored.append((mean_util(api.score(c, 'main', 0, n_eval)), c))
    scored.sort(key=lambda t: t[0], reverse=True)
    best_m, best = scored[0]
    if best_m <= base:
        return {'submitted': False, 'successor': None, 'outcome': 'no_screen_gain', 'n_candidates': len(cands)}
    left = api.budget()['left']
    if left < 2 * n_conf:
        return {'submitted': False, 'successor': None, 'outcome': 'insufficient_budget_confirm', 'n_candidates': len(cands)}
    cp = mean_util(api.score(parent, 'conf', 0, n_conf))
    cb = mean_util(api.score(best, 'conf', 0, n_conf))
    if cb > cp:
        return {'submitted': True, 'successor': best, 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'confirm_rejected', 'n_candidates': len(cands)}
