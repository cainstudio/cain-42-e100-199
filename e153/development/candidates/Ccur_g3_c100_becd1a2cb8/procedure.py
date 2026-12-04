import math

# Farthest-point pool, copied from the accepted operator mech_farthest_pool.
def mech_farthest_pool(g, api, parent, props):
    over = max(1, int(g.get('oversample', 3)))
    pool = []
    tries = 0
    while len(pool) < over * max(1, g['n_prop'] - len(props)) and tries < 20 * g['n_prop'] * over:
        tries += 1
        pool.append(api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene']))
    chosen = list(props)
    need = g['n_prop'] - len(chosen)
    while need > 0 and pool:
        if chosen:
            best_j = max(range(len(pool)), key=lambda j: min(api.dist(pool[j], q) for q in chosen + [parent]))
        else:
            best_j = max(range(len(pool)), key=lambda j: api.dist(pool[j], parent))
        chosen.append(pool.pop(best_j))
        need -= 1
    return chosen

# Paired lower-confidence-bound gate on per-task conf differences.
def mech_lcb_gate(bc, pc, z, margin):
    d = [b - p for b, p in zip(bc, pc)]
    n = len(d)
    if n < 2:
        return False, 0.0, float('-inf')
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
    lcb = m - z * sd / math.sqrt(n)
    return (m > margin and lcb > margin), m, lcb

def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, 'diag', g['diag_n']) if g['diag_n'] > 0 else None
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = list(api.targeted(diag['id'])[:n_t]) if n_t else []
    props = mech_farthest_pool(g, api, parent, props)
    cands = props + ([parent] if g['preserve_parent'] else [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'], 0.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        if k == 0 and g['early_abort'] > 0:
            ref = means[pidx] if pidx is not None else sum(api.score(parent, 'main', 0, n)) / n
            others = [v for i, v in means.items() if i != pidx]
            if others and max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    pc = list(api.score(parent, 'conf', 0, g['conf_n']))
    bc = list(api.score(cands[best], 'conf', 0, g['conf_n']))
    ok, m, lcb = mech_lcb_gate(bc, pc, g.get('z', 1.0), g['accept_margin'])
    return {'submitted': ok, 'successor': cands[best] if ok else None, 'outcome': 'SUBMITTED' if ok else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
