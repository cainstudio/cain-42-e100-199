import math
def _gains(a, b):
    return [x - y for x, y in zip(a, b)]
def _mean(v):
    return sum(v) / len(v) if v else 0.0
def mech_jitter_candidates(api, parent, sigma, k):
    return [api.jitter(parent, sigma) for _ in range(k)]
def mech_flat_main_screen(api, parent, cands, main_n):
    p_main = api.score(parent, 'main', 0, main_n)
    c_main = [api.score(c, 'main', 0, main_n) for c in cands]
    return [_mean(_gains(c, p_main)) for c in c_main]
def mech_pick_best(means):
    return max(range(len(means)), key=lambda i: means[i])
def mech_top_m(means, m):
    order = sorted(range(len(means)), key=lambda i: (-means[i], i))
    return order[:m]
def mech_holdout_select(api, parent, cands, top, main_n, hold_n):
    p_h = api.score(parent, 'main', main_n, main_n + hold_n)
    best, bestv = None, None
    for i in top:
        c_h = api.score(cands[i], 'main', main_n, main_n + hold_n)
        v = _mean(_gains(c_h, p_h))
        if bestv is None or v > bestv:
            best, bestv = i, v
    return best, bestv
def mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin):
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
    m = g.get('hold_m', 2)
    hold_n = g.get('hold_n', main_n)
    extra = conf_n // 2
    parent = api.parent()
    cands = []
    try:
        cands = mech_jitter_candidates(api, parent, sigma, k)
        means = mech_flat_main_screen(api, parent, cands, main_n)
        best = mech_pick_best(means)
        if means[best] <= margin:
            return {'submitted': False, 'successor': None, 'outcome': 'no_main_gain', 'n_candidates': len(cands)}
        top = mech_top_m(means, m)
        sel, hv = mech_holdout_select(api, parent, cands, top, main_n, hold_n)
        if hv is None or hv <= margin:
            return {'submitted': False, 'successor': None, 'outcome': 'holdout_reject', 'n_candidates': len(cands)}
        cfg = cands[sel]
        outcome = mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin)
        sub = outcome == 'promoted'
        return {'submitted': sub, 'successor': cfg if sub else None, 'outcome': outcome, 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
