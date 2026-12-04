import math

def _zstat(diffs):
    n = len(diffs)
    if n == 0:
        return 0.0, 0.0, 0.0
    mu = sum(diffs) / n
    var = sum((d - mu) ** 2 for d in diffs) / (n - 1) if n > 1 else 0.0
    se = math.sqrt(var / n)
    z = mu / se if se > 0 else (float('inf') if mu > 0 else 0.0)
    return mu, z, se

def research(g, api):
    parent = api.parent()
    diag = None
    if g['diag_n'] > 0:
        diag = api.diagnose(parent, 'diag', g['diag_n'])
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = list(api.targeted(diag['id'])[:n_t]) if n_t else []
    tries = 0
    while len(props) < g['n_prop'] and tries < 20 * max(1, g['n_prop']):
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        props.append(c)
    cands = props + ([parent] if g['preserve_parent'] else [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    stages = (g['s1'], g['s2'], g['s3'])
    targets = [sum(stages[:k + 1]) for k in range(len(stages))]
    keep = (g['keep1'], g['keep2'], 0.0)
    parent_s1 = None
    for k, tot in enumerate(targets):
        for i in alive:
            start = len(scores[i])
            if tot > start:
                scores[i] += list(api.score(cands[i], 'main', start, tot))
        means = {i: (sum(scores[i]) / len(scores[i])) if scores[i] else -float('inf') for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is None:
                parent_s1 = sum(api.score(parent, 'main', 0, tot)) / tot
                ref = parent_s1
                others = list(means.values())
            else:
                ref = means[pidx]
                others = [v for i, v in means.items() if i != pidx]
            if max(others, default=-float('inf')) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    nconf = max(1, g['conf_n'])
    pc = list(api.score(parent, 'conf', 0, nconf))
    bc = list(api.score(cands[best], 'conf', 0, nconf))
    diffs = [b - p for b, p in zip(bc, pc)]
    if len(diffs) == 0:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    mu_d, z, se = _zstat(diffs)
    z_min = g.get('z_min', 2.0)
    pos_frac = sum(1 for d in diffs if d > 0) / len(diffs)
    if not (mu_d > g['accept_margin'] and z > z_min and pos_frac >= 0.5):
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    n2 = int(g.get('conf2_n', 0))
    reserve = int(g.get('budget_reserve', 20))
    left = api.budget().get('left', 0)
    if n2 <= 0 or left < 2 * n2 + reserve:
        return {'submitted': False, 'successor': None, 'outcome': 'REPLICATION_SKIPPED', 'n_candidates': len(props)}
    pc2 = list(api.score(parent, 'conf', nconf, nconf + n2))
    bc2 = list(api.score(cands[best], 'conf', nconf, nconf + n2))
    d2 = [b - p for b, p in zip(bc2, pc2)]
    if len(d2) == 0:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    mu2, z2, _ = _zstat(d2)
    pos2 = sum(1 for d in d2 if d > 0) / len(d2)
    all_d = diffs + d2
    mu_all, z_all, _ = _zstat(all_d)
    sub = (mu2 > g['accept_margin'] and z2 > 1.0 and pos2 >= 0.5
           and mu_all > g['accept_margin'] and z_all > z_min)
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
