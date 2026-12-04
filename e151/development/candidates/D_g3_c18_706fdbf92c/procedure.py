import math
import statistics

def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, 'diag', g['diag_n']) if g['diag_n'] > 0 else None
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = api.targeted(diag['id'])[:n_t] if n_t else []
    pool, tries = [], 0
    while len(pool) < 3 * g['n_prop'] and tries < 40 * g['n_prop']:
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if all(api.dist(c, q) > 1e-9 for q in pool):
            pool.append(c)
    chosen = list(props)
    while len(chosen) < g['n_prop'] and pool:
        anchors = chosen + [parent]
        dists = [min(api.dist(c, a) for a in anchors) for c in pool]
        j = max(range(len(pool)), key=lambda t: dists[t])
        if g['diversity'] and dists[j] < g['diversity']:
            break
        chosen.append(pool.pop(j))
    cands = chosen
    n_c = len(cands)
    if n_c == 0:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    conf_n = g['conf_n']
    alive = list(range(n_c))
    scores = {i: [] for i in alive}
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'])
    for k, n in enumerate(stages):
        need = sum(max(0, n - len(scores[i])) for i in alive)
        if api.budget()['left'] < need + 2 * conf_n:
            return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_GUARD', 'n_candidates': n_c}
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / len(scores[i]) for i in alive}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    pc = api.score(parent, 'conf', 0, conf_n)
    bc = api.score(cands[best], 'conf', 0, conf_n)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / conf_n
    sd = statistics.stdev(diffs) if conf_n > 1 else 0.0
    se = sd / math.sqrt(conf_n)
    z = g.get('z', 1.645)
    sub = gain > g['accept_margin'] and gain > z * se
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': n_c}
