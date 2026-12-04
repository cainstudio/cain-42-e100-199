def research(g, api):
    import statistics
    parent = api.parent()
    conf_n = 20
    accept_margin = 0.01
    band = 0.25 * accept_margin
    screen_n = 30
    best = None
    best_mean = None
    for _ in range(4):
        if api.budget()['left'] < screen_n + 2 * conf_n:
            break
        cand = api.jitter(parent, 0.1)
        u = api.score(cand, 'main', 0, screen_n)
        m = statistics.mean(u)
        if best_mean is None or m > best_mean:
            best, best_mean = cand, m
    if best is None:
        return {'submitted': False, 'successor': None, 'outcome': 'no_candidate', 'n_candidates': 0}
    pc = list(api.score(parent, 'conf', 0, conf_n))
    bc = list(api.score(best, 'conf', 0, conf_n))
    gain = statistics.mean(bc) - statistics.mean(pc)
    extra = 2 * conf_n
    if abs(gain - accept_margin) < band and api.budget()['left'] >= extra:
        pc += list(api.score(parent, 'conf', conf_n, 2 * conf_n))
        bc += list(api.score(best, 'conf', conf_n, 2 * conf_n))
        gain = statistics.mean(bc) - statistics.mean(pc)
    if gain > accept_margin:
        return {'submitted': True, 'successor': best, 'outcome': 'promoted', 'n_candidates': 4}
    return {'submitted': False, 'successor': None, 'outcome': 'rejected', 'n_candidates': 4}
