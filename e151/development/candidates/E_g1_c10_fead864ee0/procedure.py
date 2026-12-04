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
    scores = {i: [] for i in alive}
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'], 0.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    if g['preserve_parent'] and best == len(cands) - 1:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    n_c = g['conf_n']
    extra = g['conf_extra']
    pc = api.score(parent, 'conf', 0, n_c)
    bc = api.score(cands[best], 'conf', 0, n_c)
    d = [b - p for b, p in zip(bc, pc)]
    m = sum(d) / len(d)
    sd = statistics.pstdev(d) or 1e-9
    z = m * math.sqrt(len(d)) / sd
    if g['z_lo'] <= z < g['z_min'] and api.budget()['left'] >= 2 * extra:
        pe = api.score(parent, 'conf', n_c, n_c + extra)
        be = api.score(cands[best], 'conf', n_c, n_c + extra)
        d += [b - p for b, p in zip(be, pe)]
        m = sum(d) / len(d)
        sd = statistics.pstdev(d) or 1e-9
        z = m * math.sqrt(len(d)) / sd
    sub = m > g['accept_margin'] and z >= g['z_min']
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
