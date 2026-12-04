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


def paired_lcb_gate(pc, bc, z):
    m_len = min(len(pc), len(bc))
    if m_len < 2:
        return -float('inf')
    d = [bc[i] - pc[i] for i in range(m_len)]
    n = len(d)
    m = sum(d) / n
    var = sum((x - m) ** 2 for x in d) / (n - 1)
    return m - z * math.sqrt(var / n)


def research(g, api):
    parent = api.parent()
    diag = None
    if g['diag_n'] > 0:
        diag = api.diagnose(parent, 'diag', g['diag_n'])
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    targeted = list(api.targeted(diag['id']) or []) if n_t else []
    props = targeted[:n_t] if n_t else []
    props = mech_farthest_pool(g, api, parent, props)
    cands = props + ([parent] if g['preserve_parent'] else [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': len(props)}
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'], 0.0)
    for k, end in enumerate(stages):
        for i in alive:
            short = end - len(scores[i])
            if short > 0:
                scores[i] += list(api.score(cands[i], 'main', len(scores[i]), end))
        means = {i: (sum(scores[i]) / len(scores[i]) if scores[i] else -float('inf')) for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                ps = list(api.score(parent, 'main', 0, end))
                ref = sum(ps) / max(1, len(ps))
            others = [means[i] for i in alive if i != pidx]
            if others and max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    conf_n = max(1, g['conf_n'])
    pc = list(api.score(parent, 'conf', 0, conf_n))
    bc = list(api.score(cands[best], 'conf', 0, conf_n))
    m_len = min(len(pc), len(bc))
    if m_len == 0:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    gain = (sum(bc[:m_len]) - sum(pc[:m_len])) / m_len
    lcb = paired_lcb_gate(pc, bc, g.get('lcb_z', 1.0))
    sub = gain > g['accept_margin'] and lcb > 0.0
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
