def mech_halving_screen(api, parent, cands, main_n, keep):
    h = max(1, main_n // 2)
    p1 = api.score(parent, 'main', 0, h)
    c1 = [api.score(c, 'main', 0, h) for c in cands]
    s1 = [_mean(_gains(c, p1)) for c in c1]
    order = sorted(range(len(cands)), key=lambda i: -s1[i])[:keep]
    p2 = api.score(parent, 'main', h, main_n)
    means = {}
    for i in order:
        c2 = api.score(cands[i], 'main', h, main_n)
        means[i] = _mean(_gains(c1[i] + c2, p1 + p2))
    best = max(means, key=lambda i: means[i])
    return best, means[best]

def research(g, api):
    margin = g.get('accept_margin', 0.0)
    main_n = g.get('main_n', 40)
    conf_n = g.get('conf_n', 40)
    k = g.get('k', 8)
    sigma = g.get('sigma', 0.1)
    keep = g.get('keep', 2)
    extra = conf_n // 2
    parent = api.parent()
    cands = []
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
