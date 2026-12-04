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

def sequential_confirm(g, api, parent_c, cand):
    h = g['conf_n']
    m = g.get('conf2_n', 0)
    pc = api.score(parent_c, 'conf', 0, h)
    bc = api.score(cand, 'conf', 0, h)
    gain = (sum(bc) - sum(pc)) / h
    if not gain > g['accept_margin']:
        return False, gain
    if m <= 0:
        return True, gain
    pc2 = api.score(parent_c, 'conf', h, h + m)
    bc2 = api.score(cand, 'conf', h, h + m)
    gain2 = (sum(bc2) - sum(pc2)) / m
    pooled = (gain * h + gain2 * m) / (h + m)
    return (gain2 > 0 and pooled > g['accept_margin']), pooled

def research(g, api):
    parent = api.parent()
    diag = None
    if g['diag_n'] > 0:
        diag = api.diagnose(parent, 'diag', g['diag_n'])
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = api.targeted(diag['id'])[:n_t] if n_t else []
    props = mech_farthest_pool(g, api, parent, props)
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
    sub, _gain = sequential_confirm(g, api, parent, cands[best])
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
