def mech_diverse_select(pool, parent, need, api):
    '''Greedy max-min selection of up to need configs from pool, seeded by the config farthest from parent. Uses only the free api.dist.'''
    pool = list(pool)
    chosen = []
    if not pool or need <= 0:
        return chosen
    start = max(range(len(pool)), key=lambda i: api.dist(pool[i], parent))
    chosen.append(pool.pop(start))
    while pool and len(chosen) < need:
        j = max(range(len(pool)), key=lambda i: min(api.dist(pool[i], q) for q in chosen))
        chosen.append(pool.pop(j))
    return chosen

def mech_pooled_gate(api, parent, cfg, conf_n, margin):
    '''Two-stage confirmation: the base paired mean gain on conf_n tasks must clear margin; then an extra paired block of conf_n//2 tasks is pooled in when the remaining budget covers it, and the pooled mean must still clear margin.'''
    pc = list(api.score(parent, 'conf', 0, conf_n))
    bc = list(api.score(cfg, 'conf', 0, conf_n))
    if (sum(bc) - sum(pc)) / conf_n <= margin:
        return False
    extra = conf_n // 2
    if extra > 0 and api.budget()['left'] >= 2 * extra:
        pc += list(api.score(parent, 'conf', conf_n, conf_n + extra))
        bc += list(api.score(cfg, 'conf', conf_n, conf_n + extra))
    return (sum(bc) - sum(pc)) / len(pc) > margin

def research(g, api):
    parent = api.parent()
    diag = None
    if g['diag_n'] > 0:
        diag = api.diagnose(parent, 'diag', g['diag_n'])
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = api.targeted(diag['id'])[:n_t] if n_t else []
    need = g['n_prop'] - len(props)
    pool = []
    tries = 0
    while len(pool) < 2 * need and tries < 20 * max(1, need):
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        pool.append(c)
    props = props + mech_diverse_select(pool, parent, need, api)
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
    sub = mech_pooled_gate(api, parent, cands[best], g['conf_n'], g['accept_margin'])
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
