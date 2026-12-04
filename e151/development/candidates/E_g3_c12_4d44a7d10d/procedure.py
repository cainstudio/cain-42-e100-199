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
    cands = props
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
    N = g['conf_n']
    h = N // 2
    pc1 = api.score(parent, 'conf', 0, h)
    bc1 = api.score(cands[best], 'conf', 0, h)
    pc2 = api.score(parent, 'conf', h, N)
    bc2 = api.score(cands[best], 'conf', h, N)
    d1 = [b - a for a, b in zip(pc1, bc1)]
    d2 = [b - a for a, b in zip(pc2, bc2)]
    m1 = sum(d1) / max(1, len(d1))
    m2 = sum(d2) / max(1, len(d2))
    gain = (sum(d1) + sum(d2)) / max(1, len(d1) + len(d2))
    sub = m1 > 0 and m2 > 0 and gain > g['accept_margin']
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
