import math, random, statistics

def _mean(x):
    return statistics.fmean(x) if x else 0.0

def _gains(api, cand, base_cfg, pool, start, end):
    a = api.score(cand, pool, start, end)
    b = api.score(base_cfg, pool, start, end)
    return [x - y for x, y in zip(a, b)]

def research(g, api):
    parent = api.parent()
    screen_n = 30
    conf_n = 40
    accept_margin = 0.01
    cands = []
    try:
        diag = api.diagnose(parent, 'diag', 40)
        cands.extend(api.targeted(diag['id'], parent))
    except Exception:
        pass
    for _ in range(12):
        cands.append(api.jitter(parent, 0.1))
    scored = []
    for c in cands:
        if api.budget()['left'] < screen_n:
            break
        gg = _gains(api, c, parent, 'main', 0, screen_n)
        scored.append((_mean(gg), c))
    if not scored:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': len(cands)}
    scored.sort(key=lambda t: -t[0])
    best = scored[0][1]
    if api.budget()['left'] < conf_n:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_LOW', 'n_candidates': len(cands)}
    g1 = _gains(api, best, parent, 'conf', 0, conf_n)
    gain = _mean(g1)
    if gain <= accept_margin:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(cands)}
    if gain >= 2 * accept_margin:
        return {'submitted': True, 'successor': best, 'outcome': 'ACCEPTED', 'n_candidates': len(cands)}
    if api.budget()['left'] < conf_n:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_LOW', 'n_candidates': len(cands)}
    g2 = _gains(api, best, parent, 'conf', conf_n, 2 * conf_n)
    combined = _mean(g1 + g2)
    if combined > accept_margin and _mean(g2) > 0:
        return {'submitted': True, 'successor': best, 'outcome': 'ACCEPTED_2BATCH', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(cands)}
