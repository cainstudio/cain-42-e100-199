def mech_farthest_pool(g, api, parent, props):
    n_prop = max(1, int(g.get('n_prop', 4)))
    over = max(1, int(g.get('oversample', 3)))
    sigma = g.get('sigma', 0.2)
    p_gene = g.get('p_gene', 0.35)
    pool = []
    tries = 0
    while len(pool) < over * max(1, n_prop - len(props)) and tries < 20 * n_prop * over:
        tries += 1
        pool.append(api.jitter(parent, sigma, genes=True, p_gene=p_gene))
    chosen = list(props)
    need = n_prop - len(chosen)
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


def _left(api):
    try:
        return int(api.budget().get('left', 0))
    except Exception:
        return 0


def research(g, api):
    parent = api.parent()
    n_prop = max(1, int(g.get('n_prop', 4)))
    diag_n = int(g.get('diag_n', 0))
    frac = g.get('frac_targeted', 0.5)
    diag = None
    if diag_n > 0 and _left(api) >= diag_n:
        try:
            diag = api.diagnose(parent, 'diag', diag_n)
        except Exception:
            diag = None
    n_t = int(round(n_prop * frac)) if (diag and diag.get('id') is not None) else 0
    targeted = []
    if n_t:
        try:
            targeted = list(api.targeted(diag['id']) or [])
        except Exception:
            targeted = []
    props = targeted[:n_t] if n_t else []
    props = mech_farthest_pool(g, api, parent, props)
    preserve = bool(g.get('preserve_parent', True))
    cands = props + ([parent] if preserve else [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': len(props)}
    pidx = len(cands) - 1 if preserve else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    stages = (int(g.get('s1', 10)), int(g.get('s2', 30)), int(g.get('s3', 60)))
    keep = (g.get('keep1', 0.5), g.get('keep2', 0.5), 0.0)
    early = g.get('early_abort', 0.0)
    for k, end in enumerate(stages):
        for i in alive:
            short = end - len(scores[i])
            if short > 0:
                if _left(api) < short:
                    return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_STOP', 'n_candidates': len(props)}
                got = list(api.score(cands[i], 'main', len(scores[i]), end) or [])
                scores[i] += got
        means = {i: (sum(scores[i]) / len(scores[i]) if scores[i] else -float('inf')) for i in alive}
        if k == 0 and early > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                ps = list(api.score(parent, 'main', 0, end) or [])
                ref = sum(ps) / max(1, len(ps))
            others = [means[i] for i in alive if i != pidx]
            if others and max(others) < ref + early:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    conf_n = max(1, int(g.get('conf_n', 20)))
    if _left(api) < 2 * conf_n:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_STOP', 'n_candidates': len(props)}
    pc = list(api.score(parent, 'conf', 0, conf_n) or [])
    bc = list(api.score(cands[best], 'conf', 0, conf_n) or [])
    m_len = min(len(pc), len(bc))
    if m_len == 0:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    gain = (sum(bc[:m_len]) - sum(pc[:m_len])) / m_len
    lcb = paired_lcb_gate(pc, bc, g.get('lcb_z', 1.0))
    sub = gain > g.get('accept_margin', 0.0) and lcb > 0.0
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
