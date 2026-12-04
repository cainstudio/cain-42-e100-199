def research(g, api):
    import math
    import statistics

    def mean(xs):
        return sum(xs) / len(xs)

    def gain_ok(d, margin, z):
        if len(d) < 2:
            return False
        m = mean(d)
        if m <= margin:
            return False
        s = statistics.stdev(d)
        if s == 0:
            return True
        return m / (s / math.sqrt(len(d))) >= z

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
    n = g['conf_n']
    margin = g['accept_margin']
    pc = api.score(parent, 'conf', 0, n)
    bc = api.score(cands[best], 'conf', 0, n)
    d = [b - p for b, p in zip(bc, pc)]
    if not gain_ok(d, margin, g.get('z_min', 1.0)):
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    left = api.budget()['left']
    r = min(g.get('rep_n', 64), left // 2)
    if r >= g.get('rep_min', 16):
        pr = api.score(parent, 'conf', n, n + r)
        br = api.score(cands[best], 'conf', n, n + r)
        dr = [b - p for b, p in zip(br, pr)]
        rep_ok = mean(dr) > margin
        ok = rep_ok and gain_ok(d + dr, margin, g.get('z_min', 1.0))
    else:
        ok = gain_ok(d, margin, g.get('z_solo', 2.0))
    return {'submitted': ok, 'successor': cands[best] if ok else None, 'outcome': 'SUBMITTED' if ok else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
