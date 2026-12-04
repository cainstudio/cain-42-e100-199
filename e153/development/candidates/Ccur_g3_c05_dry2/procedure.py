import math
import statistics

def _mean(xs):
    return sum(xs) / len(xs) if xs else float('-inf')

def research(g, api):
    G = {'screen_n': 8, 'n_cands': 6, 'conf_n': 12, 'accept_margin': 0.0, 'z_conf': 1.0, 'sigma': 0.2}
    cfg = dict(G)
    if isinstance(g, dict):
        for k in G:
            if k in g:
                cfg[k] = g[k]
    n = cfg['screen_n']
    if api.budget()['left'] < n + cfg['n_cands'] * n + 2 * cfg['conf_n']:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_BUDGET', 'n_candidates': 0}
    parent = api.parent()
    pm = _mean(api.score(parent, 'main', 0, n))
    cands = [api.jitter(parent, cfg['sigma']) for _ in range(cfg['n_cands'])]
    scored = []
    for c in cands:
        scored.append((_mean(api.score(c, 'main', 0, n)), c))
    alive = sorted([s for s in scored if s[0] > pm], key=lambda s: -s[0])
    if not alive:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_SURVIVOR', 'n_candidates': len(cands)}
    best = alive[0][1]
    pc = api.score(parent, 'conf', 0, cfg['conf_n'])
    bc = api.score(best, 'conf', 0, cfg['conf_n'])
    d = [b - p for b, p in zip(bc, pc)]
    m = sum(d) / len(d)
    sd = statistics.stdev(d) if len(d) > 1 else 0.0
    lcb = m - cfg['z_conf'] * sd / math.sqrt(len(d))
    sub = (m > cfg['accept_margin']) and (lcb > 0.0)
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(cands)}
