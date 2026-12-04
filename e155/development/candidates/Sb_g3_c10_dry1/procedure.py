import math
import statistics


def _lcb(d, z):
    n = len(d)
    if n == 0:
        return 0.0, -1e9
    m = sum(d) / n
    sd = statistics.stdev(d) if n > 1 else 0.0
    return m, m - z * sd / math.sqrt(n)


def _mean(x):
    return sum(x) / len(x) if len(x) > 0 else -1e9


def research(g, api):
    parent = api.parent()
    diag = None
    if g['diag_n'] > 0:
        diag = api.diagnose(parent, 'diag', g['diag_n'])
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = list(api.targeted(diag['id']))[:n_t] if n_t else []
    tries = 0
    while len(props) < g['n_prop'] and tries < 20 * max(1, g['n_prop']):
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        props.append(c)
    cands = props + ([parent] if g['preserve_parent'] else [])
    if len(cands) == 0:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    alive = list(range(len(cands)))
    scores = {i: [] for i in range(len(cands))}
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'], 0.0)
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += list(api.score(cands[i], 'main', len(scores[i]), n))
        means = {i: _mean(scores[i]) for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                ref = _mean(list(api.score(parent, 'main', 0, n)))
            others = [v for i, v in means.items() if i != pidx]
            if others and max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    n0 = g['conf_n']
    pc = list(api.score(parent, 'conf', 0, n0))
    bc = list(api.score(cands[best], 'conf', 0, n0))
    d = [b - p for b, p in zip(bc, pc)]
    m, low = _lcb(d, g['z'])
    ext = g['ext']
    if ext > 0 and m > g['accept_margin'] and low <= g['accept_margin'] and api.budget()['left'] >= 2 * ext:
        pc2 = list(api.score(parent, 'conf', n0, n0 + ext))
        bc2 = list(api.score(cands[best], 'conf', n0, n0 + ext))
        d = d + [b - p for b, p in zip(bc2, pc2)]
        m, low = _lcb(d, g['z'])
    sub = low > g['accept_margin']
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
