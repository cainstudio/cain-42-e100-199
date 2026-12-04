import math
def _gains(a, b):
    return [x - y for x, y in zip(a, b)]
def _mean(v):
    return sum(v) / len(v) if v else 0.0
def _se(v):
    if len(v) < 2:
        return float('inf')
    m = _mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
def mech_jitter_candidates(api, parent, sigma, k):
    return [api.jitter(parent, sigma) for _ in range(k)]
def mech_flat_main_screen(api, parent, cands, main_n):
    p_main = api.score(parent, 'main', 0, main_n)
    return [_mean(_gains(api.score(c, 'main', 0, main_n), p_main)) for c in cands]
def mech_top_confirm(api, parent, cands, means, margin, conf_n, extra, top):
    order = sorted(range(len(means)), key=lambda i: -means[i])[:top]
    order = [i for i in order if means[i] > margin]
    if not order:
        return None, 'no_main_gain'
    p_conf = api.score(parent, 'conf', 0, conf_n)
    base = []
    for i in order:
        c_conf = api.score(cands[i], 'conf', 0, conf_n)
        if _mean(_gains(c_conf, p_conf)) > margin:
            base.append((i, c_conf))
    if not base:
        return None, 'base_conf_reject'
    use_ext = extra > 0 and api.budget()['left'] >= extra * (1 + len(base))
    p_pool = list(p_conf)
    if use_ext:
        p_pool += list(api.score(parent, 'conf', conf_n, conf_n + extra))
    best = None
    for i, c_conf in base:
        c_pool = list(c_conf)
        if use_ext:
            c_pool += list(api.score(cands[i], 'conf', conf_n, conf_n + extra))
        d = _gains(c_pool, p_pool)
        m = _mean(d)
        lcb = m - _se(d)
        if best is None or lcb > best[0]:
            best = (lcb, i, m)
    lcb, i, m = best
    if m > margin and lcb > margin:
        return cands[i], 'promoted'
    return None, 'pooled_conf_reject'
def research(g, api):
    margin = g.get('accept_margin', 0.0)
    main_n = g.get('main_n', 40)
    conf_n = g.get('conf_n', 40)
    k = g.get('k', 8)
    sigma = g.get('sigma', 0.1)
    top = g.get('top', 2)
    extra = conf_n // 2
    parent = api.parent()
    cands = []
    try:
        cands = mech_jitter_candidates(api, parent, sigma, k)
        means = mech_flat_main_screen(api, parent, cands, main_n)
        cfg, outcome = mech_top_confirm(api, parent, cands, means, margin, conf_n, extra, top)
        sub = outcome == 'promoted'
        return {'submitted': sub, 'successor': cfg if sub else None, 'outcome': outcome, 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
