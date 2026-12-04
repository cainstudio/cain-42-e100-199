import math
def _gains(a, b):
    return [x - y for x, y in zip(a, b)]
def _mean(v):
    return sum(v) / len(v) if v else 0.0
def mech_jitter_candidates(api, parent, sigma, k):
    '''Draw k independent jittered variants of parent using default gene settings.'''
    return [api.jitter(parent, sigma) for _ in range(k)]
def mech_halving_screen(api, parent, cands, main_n, keep):
    '''Successive halving on main: score all candidates on first half, keep top keep, extend survivors to full main_n. Returns (index, pooled mean gain).'''
    h = max(1, main_n // 2)
    p1 = api.score(parent, 'main', 0, h)
    c1 = [api.score(c, 'main', 0, h) for c in cands]
    s1 = [_mean(_gains(c, p1)) for c in c1]
    if main_n <= h:
        best = max(range(len(cands)), key=lambda i: (s1[i], -i))
        return best, s1[best]
    n_keep = max(1, min(keep, len(cands)))
    order = sorted(range(len(cands)), key=lambda i: (-s1[i], i))[:n_keep]
    p2 = api.score(parent, 'main', h, main_n)
    means = {}
    for i in order:
        c2 = api.score(cands[i], 'main', h, main_n)
        means[i] = _mean(_gains(c1[i] + c2, p1 + p2))
    best = max(means, key=lambda i: (means[i], -i))
    return best, means[best]
def mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin):
    '''Confirm cfg on the conf pool, pooling an extra conf batch when budget allows. Returns outcome string.'''
    p_conf = api.score(parent, 'conf', 0, conf_n)
    c_conf = api.score(cfg, 'conf', 0, conf_n)
    if _mean(_gains(c_conf, p_conf)) <= margin:
        return 'base_conf_reject'
    pooled_p = list(p_conf)
    pooled_c = list(c_conf)
    if extra > 0 and api.budget()['left'] >= 2 * extra:
        p_ext = api.score(parent, 'conf', conf_n, conf_n + extra)
        c_ext = api.score(cfg, 'conf', conf_n, conf_n + extra)
        pooled_p += list(p_ext)
        pooled_c += list(c_ext)
    if _mean(_gains(pooled_c, pooled_p)) > margin:
        return 'promoted'
    return 'pooled_conf_reject'
def research(g, api):
    margin = g.get('accept_margin', 0.0)
    main_n = g.get('main_n', 40)
    conf_n = g.get('conf_n', 40)
    k = g.get('k', 8)
    sigma = g.get('sigma', 0.1)
    keep = g.get('keep', 2)
    extra = conf_n // 2
    cands = []
    parent = api.parent()
    try:
        cands = mech_jitter_candidates(api, parent, sigma, k)
        best, best_mean = mech_halving_screen(api, parent, cands, main_n, keep)
        if best_mean <= margin:
            return {'submitted': False, 'successor': None, 'outcome': 'no_main_gain', 'n_candidates': len(cands)}
        cfg = cands[best]
        outcome = mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin)
        sub = outcome == 'promoted'
        return {'submitted': sub, 'successor': cfg if sub else None, 'outcome': outcome, 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
