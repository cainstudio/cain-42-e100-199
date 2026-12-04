import math

def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, 'diag', g['diag_n']) if g['diag_n'] > 0 else None
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = list(api.targeted(diag['id']))[:n_t] if n_t else []
    tries = 0
    while len(props) < g['n_prop'] and tries < 20 * max(1, g['n_prop']):
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        props.append(c)
    if not props and not g['preserve_parent']:
        props.append(api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene']))
    cands = props + ([parent] if g['preserve_parent'] else [])
    n_c = len(cands)
    pidx = n_c - 1 if g['preserve_parent'] else None
    scores = {i: [] for i in range(n_c)}
    alive = list(range(n_c))
    stages = (g['s1'], g['s2'], g['s3'])
    keep = (g['keep1'], g['keep2'])

    def mean_of(i):
        return sum(scores[i]) / len(scores[i]) if scores[i] else float('-inf')

    for k, n in enumerate(stages):
        for i in alive:
            if n > len(scores[i]):
                scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: mean_of(i) for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is not None:
                ref = means[pidx]
            else:
                ps = api.score(parent, 'main', 0, n)
                ref = sum(ps) / len(ps) if ps else float('-inf')
            others = [v for i, v in means.items() if i != pidx]
            if not others or max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        if k < 2:
            nk = max(1, int(round(len(alive) * keep[k])))
        else:
            nk = 1
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]

    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}

    n_conf = max(1, g['conf_n'])
    pc = api.score(parent, 'conf', 0, n_conf)
    bc = api.score(cands[best], 'conf', 0, n_conf)
    d = [b - p for b, p in zip(bc, pc)]
    if not d:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    gain = sum(d) / len(d)
    m = gain
    se = math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d)) if len(d) > 1 else float('inf')
    sub = gain > g['accept_margin'] and gain > se
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
