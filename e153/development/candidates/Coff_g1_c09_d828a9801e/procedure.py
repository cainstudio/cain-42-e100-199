def research(g, api):
    import math, random, statistics
    parent = api.parent()
    conf_n = 30
    if api.budget()['left'] < conf_n:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': 0}
    pc = api.score(parent, 'conf', 0, conf_n)
    best = None
    best_gain = None
    best_sd = 0.0
    n_cand = 0
    for _ in range(8):
        if api.budget()['left'] < conf_n:
            break
        c = api.jitter(parent, 0.3)
        n_cand += 1
        bc = api.score(c, 'conf', 0, conf_n)
        d = [x - y for x, y in zip(bc, pc)]
        gain = sum(d) / conf_n
        sd = statistics.stdev(d) if conf_n > 1 else 0.0
        if best_gain is None or gain > best_gain:
            best, best_gain, best_sd = c, gain, sd
    if best is None:
        return {'submitted': False, 'successor': None, 'outcome': 'no_candidates', 'n_candidates': n_cand}
    z = 1.0
    margin = 0.0
    sub = best_gain > margin and best_gain > z * best_sd / math.sqrt(conf_n)
    return {'submitted': bool(sub), 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': n_cand}