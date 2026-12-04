def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, 'diag', g['diag_n']) if g['diag_n'] > 0 else None
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = api.targeted(diag['id'])[:n_t] if n_t else []
    tries = 0
    while len(props) < g['n_prop'] and tries < 20 * g['n_prop']:
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        props.append(c)
    cands = props
    scores = {i: [] for i in range(len(cands))}
    alive = list(range(len(cands)))
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'])
    z_el = g.get('z_elim', 1.0)
    for k, n in enumerate(stages):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        mu = {i: sum(scores[i]) / len(scores[i]) for i in alive}
        se = {i: (statistics.stdev(scores[i]) / math.sqrt(len(scores[i]))) if len(scores[i]) > 1 else 0.0 for i in alive}
        best_lcb = max(mu[i] - z_el * se[i] for i in alive)
        alive = [i for i in alive if mu[i] + z_el * se[i] >= best_lcb]
        nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        alive = sorted(alive, key=lambda i: (-mu[i], i))[:nk]
    best = alive[0]
    need = 2 * g['conf_n']
    if api.budget()['left'] < need:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_GUARD', 'n_candidates': len(props)}
    pc = api.score(parent, 'conf', 0, g['conf_n'])
    bc = api.score(cands[best], 'conf', 0, g['conf_n'])
    d = [b - p for b, p in zip(bc, pc)]
    gain = sum(d) / len(d)
    se_c = statistics.stdev(d) / math.sqrt(len(d))
    sub = gain > g['accept_margin'] + g.get('z_conf', 1.645) * se_c and gain > 0
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
