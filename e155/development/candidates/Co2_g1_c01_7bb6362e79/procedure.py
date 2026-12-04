def research(g, api):
    import math, statistics
    cfg = {'accept_margin': 0.0, 'n_cand': 8, 'n_main': 20, 'n_conf': 20, 'sigma': 0.1}
    cfg.update(g or {})
    parent = api.parent()
    need = (cfg['n_cand'] + 1) * cfg['n_main'] + 2 * cfg['n_conf']
    if api.budget()['left'] < need:
        return {'submitted': False, 'successor': None, 'outcome': 'insufficient_budget', 'n_candidates': 0}
    pm = api.score(parent, 'main', 0, cfg['n_main'])
    pbase = sum(pm) / len(pm)
    cands = [api.jitter(parent, cfg['sigma']) for _ in range(cfg['n_cand'])]
    best, best_mu = None, -math.inf
    for c in cands:
        s = api.score(c, 'main', 0, cfg['n_main'])
        mu = sum(s) / len(s)
        if mu > best_mu:
            best, best_mu = c, mu
    if best is None or best_mu <= pbase:
        return {'submitted': False, 'successor': None, 'outcome': 'no_improvement', 'n_candidates': len(cands)}
    n = cfg['n_conf']
    pc = api.score(parent, 'conf', 0, n)
    bc = api.score(best, 'conf', 0, n)
    d = [b - p for b, p in zip(bc, pc)]
    gain = sum(d) / len(d)
    se = statistics.stdev(d) / math.sqrt(len(d)) if len(d) > 1 else math.inf
    sub = gain - 1.0 * se > cfg['accept_margin']
    return {'submitted': bool(sub), 'successor': best if sub else None, 'outcome': 'confirmed' if sub else 'rejected_by_confirmation', 'n_candidates': len(cands)}
