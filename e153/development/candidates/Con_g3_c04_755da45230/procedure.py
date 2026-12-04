import math
def _gains(a, b):
    return [x - y for x, y in zip(a, b)]
def _mean(v):
    return sum(v) / len(v) if v else 0.0
def mech_jitter_candidates(api, parent, sigma, k):
    '''Draw k independent jittered variants of parent using default gene settings.'''
    return [api.jitter(parent, sigma) for _ in range(k)]
def mech_flat_main_screen(api, parent, cands, main_n):
    '''Score parent and all candidates once on the full main pool; return mean gain per candidate.'''
    p_main = api.score(parent, 'main', 0, main_n)
    c_main = [api.score(c, 'main', 0, main_n) for c in cands]
    return [_mean(_gains(c, p_main)) for c in c_main]
def mech_pick_best(means):
    '''Index of the highest mean gain, first index on ties.'''
    return max(range(len(means)), key=lambda i: means[i])
def mem_sign_confirm(api, parent, cfg, conf_n, extra, margin):
    '''Base conf gate, then require the independent extra conf batch to also show positive mean gain before promotion.'''
    p_conf = api.score(parent, 'conf', 0, conf_n)
    c_conf = api.score(cfg, 'conf', 0, conf_n)
    g_base = _gains(c_conf, p_conf)
    if _mean(g_base) <= margin:
        return 'base_conf_reject'
    if extra <= 0 or api.budget()['left'] < 2 * extra:
        return 'no_extra_reject'
    p_ext = api.score(parent, 'conf', conf_n, conf_n + extra)
    c_ext = api.score(cfg, 'conf', conf_n, conf_n + extra)
    g_ext = _gains(c_ext, p_ext)
    if _mean(g_ext) <= margin:
        return 'extra_conf_reject'
    if _mean(g_base + g_ext) > margin:
        return 'promoted'
    return 'pooled_conf_reject'
def research(g, api):
    margin = g.get('accept_margin', 0.0)
    main_n = g.get('main_n', 40)
    conf_n = g.get('conf_n', 40)
    k = g.get('k', 8)
    sigma = g.get('sigma', 0.1)
    extra = conf_n // 2
    parent = api.parent()
    cands = []
    try:
        cands = mech_jitter_candidates(api, parent, sigma, k)
        means = mech_flat_main_screen(api, parent, cands, main_n)
        best = mech_pick_best(means)
        if means[best] <= margin:
            return {'submitted': False, 'successor': None, 'outcome': 'no_main_gain', 'n_candidates': len(cands)}
        cfg = cands[best]
        outcome = mem_sign_confirm(api, parent, cfg, conf_n, extra, margin)
        sub = outcome == 'promoted'
        return {'submitted': sub, 'successor': cfg if sub else None, 'outcome': outcome, 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
