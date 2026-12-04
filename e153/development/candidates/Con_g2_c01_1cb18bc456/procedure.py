import math
def _gains(a, b):
    return [x - y for x, y in zip(a, b)]
def _mean(v):
    return sum(v) / len(v) if v else 0.0
def research(g, api):
    margin = g.get('accept_margin', 0.0)
    main_n = g.get('main_n', 40)
    conf_n = g.get('conf_n', 40)
    k = g.get('k', 8)
    sigma = g.get('sigma', 0.1)
    extra = conf_n // 2
    parent = api.parent()
    try:
        cands = [api.jitter(parent, sigma) for _ in range(k)]
        p_main = api.score(parent, 'main', 0, main_n)
        c_main = [api.score(c, 'main', 0, main_n) for c in cands]
        means = [_mean(_gains(c, p_main)) for c in c_main]
        best = max(range(len(cands)), key=lambda i: means[i])
        if means[best] <= margin:
            return {'submitted': False, 'successor': None, 'outcome': 'no_main_gain', 'n_candidates': len(cands)}
        cfg = cands[best]
        p_conf = api.score(parent, 'conf', 0, conf_n)
        c_conf = api.score(cfg, 'conf', 0, conf_n)
        pooled_p = list(p_conf)
        pooled_c = list(c_conf)
        base_gain = _mean(_gains(c_conf, p_conf))
        if base_gain <= margin:
            return {'submitted': False, 'successor': None, 'outcome': 'base_conf_reject', 'n_candidates': len(cands)}
        if extra > 0 and api.budget()['left'] >= 2 * extra:
            p_ext = api.score(parent, 'conf', conf_n, conf_n + extra)
            c_ext = api.score(cfg, 'conf', conf_n, conf_n + extra)
            pooled_p += list(p_ext)
            pooled_c += list(c_ext)
        pooled_gain = _mean(_gains(pooled_c, pooled_p))
        if pooled_gain > margin:
            return {'submitted': True, 'successor': cfg, 'outcome': 'promoted', 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'pooled_conf_reject', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands) if 'cands' in dir() else 0}
