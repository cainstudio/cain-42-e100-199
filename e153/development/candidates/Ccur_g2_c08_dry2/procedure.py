import math, random, statistics

def research(g, api):
    parent = api.parent()
    conf_n = 40
    margin = 0.0
    if api.budget()['left'] < 2 * conf_n + 60:
        return {'submitted': False, 'successor': None, 'outcome': 'low_budget', 'n_candidates': 0}
    diag = api.diagnose(parent, 'main', 20)
    cands = []
    try:
        cands = list(api.targeted(diag['id'], parent))
    except Exception:
        cands = []
    random.seed(0)
    for _ in range(8):
        cands.append(api.jitter(parent, 0.1))
    best, best_mean = None, None
    for c in cands:
        if api.budget()['left'] < 2 * conf_n + 20:
            break
        s = api.score(c, 'main', 0, 20)
        m = statistics.mean(s)
        if best_mean is None or m > best_mean:
            best, best_mean = c, m
    if best is None:
        return {'submitted': False, 'successor': None, 'outcome': 'no_candidate', 'n_candidates': len(cands)}
    if api.budget()['left'] < 2 * conf_n:
        return {'submitted': False, 'successor': None, 'outcome': 'no_confirm_budget', 'n_candidates': len(cands)}
    pc = api.score(parent, 'conf', 0, conf_n)
    bc = api.score(best, 'conf', 0, conf_n)
    d = [bc[i] - pc[i] for i in range(conf_n)]
    gain = statistics.mean(d)
    se = statistics.stdev(d) / math.sqrt(conf_n)
    sub = (gain - 1.0 * se) > margin
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'promoted' if sub else 'rejected_lcb', 'n_candidates': len(cands)}
