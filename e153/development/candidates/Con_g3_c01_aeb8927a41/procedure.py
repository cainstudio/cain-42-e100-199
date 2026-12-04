import math
def _gains(a, b):
    return [x - y for x, y in zip(a, b)]
def _mean(v):
    return sum(v) / len(v) if v else 0.0
def mech_jitter_candidates(api, parent, sigma, k):
    '''Draw k jittered variants on a graded sigma ladder from 0.5*sigma to sigma for scale diversity.'''
    out = []
    for i in range(k):
        s = sigma * (0.5 + 0.5 * i / max(1, k - 1))
        out.append(api.jitter(parent, s))
    return out
def mech_flat_main_screen(api, parent, cands, main_n):
    '''Score parent and all candidates once on the full main pool; return mean gain per candidate.'''
    p_main = api.score(parent, 'main', 0, main_n)
    c_main = [api.score(c, 'main', 0, main_n) for c in cands]
    return [_mean(_gains(c, p_main)) for c in c_main]
def mech_pick_best(means):
    '''Index of the highest mean gain, first index on ties.'''
    return max(range(len(means)), key=lambda i: means[i])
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
        outcome = mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin)
        sub = outcome == 'promoted'
        return {'submitted': sub, 'successor': cfg if sub else None, 'outcome': outcome, 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
