import math
import statistics


def _lcb(d, z):
    n = len(d)
    if n < 2:
        return -1e9
    m = sum(d) / n
    s = statistics.stdev(d)
    if s == 0:
        return m
    return m - z * s / math.sqrt(n)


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
    cands = props + ([parent] if g['preserve_parent'] else [])
    alive = list(range(len(cands)))
    scores = {i: [] for i in range(len(cands))}
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'], 0.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    N = g['conf_n']
    half = N // 2
    pc1 = api.score(parent, 'conf', 0, half)
    bc1 = api.score(cands[best], 'conf', 0, half)
    d = [b - p for b, p in zip(bc1, pc1)]
    if not d or sum(d) / len(d) <= g['accept_margin']:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    need = 2 * (N - half)
    if api.budget()['left'] < need:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    pc2 = api.score(parent, 'conf', half, N)
    bc2 = api.score(cands[best], 'conf', half, N)
    d += [b - p for b, p in zip(bc2, pc2)]
    gain = sum(d) / len(d)
    sub = gain > g['accept_margin'] and _lcb(d, 1.0) > 0
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
