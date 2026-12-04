import math

def mech_lcb_gate(bc, pc, margin, z):
    '''Lower-confidence-bound test on paired confirmation differences; True if the bound exceeds the margin.'''
    diffs = [b - p for b, p in zip(bc, pc)]
    n = len(diffs)
    m = sum(diffs) / n
    var = sum((d - m) ** 2 for d in diffs) / max(1, n - 1)
    se = math.sqrt(var / n)
    return m - z * se > margin

def mech_spread_pick(pool, parent, chosen, need, api):
    '''Greedy max-min diversity selection: add the pool member farthest from the chosen set and the parent, until need is filled.'''
    chosen = list(chosen)
    pool = list(pool)
    while need > 0 and pool:
        if chosen:
            j = max(range(len(pool)), key=lambda j: min(api.dist(pool[j], q) for q in chosen + [parent]))
        else:
            j = max(range(len(pool)), key=lambda j: api.dist(pool[j], parent))
        chosen.append(pool.pop(j))
        need -= 1
    return chosen

def research(g, api):
    parent = api.parent()
    diag = None
    if g['diag_n'] > 0:
        diag = api.diagnose(parent, 'diag', g['diag_n'])
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = list(api.targeted(diag['id'])[:n_t]) if n_t else []
    over = max(1, int(g.get('oversample', 3)))
    pool = []
    tries = 0
    while len(pool) < over * max(1, g['n_prop'] - len(props)) and tries < 20 * g['n_prop'] * over:
        tries += 1
        pool.append(api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene']))
    props = mech_spread_pick(pool, parent, props, g['n_prop'] - len(props), api)
    cands = props + ([parent] if g['preserve_parent'] else [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    alive = list(range(len(cands)))
    scores = {i: [] for i in range(len(cands))}
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'], 0.0)
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / len(scores[i]) for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                ref = sum(api.score(parent, 'main', 0, n)) / n
            others = [v for i, v in means.items() if i != pidx]
            if others and max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    conf_n = max(2, int(g['conf_n']))
    if api.budget()['left'] < 2 * conf_n:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_BUDGET_FOR_CONFIRMATION', 'n_candidates': len(props)}
    pc = api.score(parent, 'conf', 0, conf_n)
    bc = api.score(cands[best], 'conf', 0, conf_n)
    sub = mech_lcb_gate(bc, pc, g['accept_margin'], g.get('lcb_z', 1.0))
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
