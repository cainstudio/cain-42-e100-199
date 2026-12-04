import math
import statistics

def research(g, api):
    parent = api.parent()
    diag = None
    if g['diag_n'] > 0:
        diag = api.diagnose(parent, 'diag', g['diag_n'])
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = api.targeted(diag['id'])[:n_t] if n_t else []
    tries = 0
    while len(props) < g['n_prop'] and tries < 20 * g['n_prop']:
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        props.append(c)
    alive = list(range(len(props)))
    scores = {i: [] for i in alive}
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'], 0.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(props[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = props[alive[0]]
    b1 = g['conf_n'] // 2
    n2 = g['conf_n'] - b1
    pc1 = api.score(parent, 'conf', 0, b1)
    bc1 = api.score(best, 'conf', 0, b1)
    d1 = [b - p for b, p in zip(bc1, pc1)]
    m1 = sum(d1) / b1
    if m1 <= g['accept_margin']:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    pc2 = api.score(parent, 'conf', b1, g['conf_n'])
    bc2 = api.score(best, 'conf', b1, g['conf_n'])
    d2 = [b - p for b, p in zip(bc2, pc2)]
    m2 = sum(d2) / n2
    d = d1 + d2
    m = sum(d) / len(d)
    lcb = m - statistics.stdev(d) / math.sqrt(len(d))
    sub = m2 > g['accept_margin'] and lcb > g['accept_margin']
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
