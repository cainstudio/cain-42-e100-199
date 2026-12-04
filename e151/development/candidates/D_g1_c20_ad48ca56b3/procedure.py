import math

def _mean_se(xs):
    n = len(xs)
    if n == 0:
        return 0.0, float('inf')
    m = sum(xs) / n
    if n < 2:
        return m, float('inf')
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(v / n)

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
    alive, scores = list(range(len(cands))), {i: [] for i in range(len(cands))}
    stages, keep = (g['s1'], g['s2'], g['s3']), (g['keep1'], g['keep2'], 0.0)
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    parent_s1 = None
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        if k == 0 and g['early_abort'] > 0:
            parent_s1 = parent_s1 if pidx is not None else sum(api.score(parent, 'main', 0, n)) / n
            ref = means[pidx] if pidx is not None else parent_s1
            if max(v for i, v in means.items() if i != pidx) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}

    def res(sub, outcome, succ=None):
        return {'submitted': sub, 'successor': succ, 'outcome': outcome, 'n_candidates': len(props)}

    conf_n = g['conf_n']
    half = conf_n // 2
    margin = g['accept_margin']
    z1 = g.get('z_early', 1.0)
    z2 = g.get('z_final', 1.645)
    guard_n = g.get('guard_n', 64)
    guard_tol = g.get('guard_tol', 0.02)

    def paired_conf(a, b):
        pc = api.score(parent, 'conf', a, b)
        bc = api.score(cands[best], 'conf', a, b)
        return [y - x for x, y in zip(pc, bc)]

    if api.budget()['left'] < 2 * half:
        return res(False, 'NO_BUDGET')
    d = paired_conf(0, half)
    m, se = _mean_se(d)
    if m - z1 * se <= margin:
        return res(False, 'CONFIRMATION_REJECTED')

    rest = conf_n - half
    if api.budget()['left'] < 2 * rest:
        return res(False, 'NO_BUDGET')
    d += paired_conf(half, conf_n)
    m, se = _mean_se(d)
    if m - z2 * se <= margin:
        return res(False, 'CONFIRMATION_REJECTED')

    if guard_n > 0 and api.budget()['left'] >= 2 * guard_n:
        lo, hi = g['diag_n'], g['diag_n'] + guard_n
        gp = api.score(parent, 'diag', lo, hi)
        gc = api.score(cands[best], 'diag', lo, hi)
        gm, _ = _mean_se([y - x for x, y in zip(gp, gc)])
        if gm < -guard_tol:
            return res(False, 'REGRESSION_GUARD')

    return res(True, 'SUBMITTED', cands[best])
