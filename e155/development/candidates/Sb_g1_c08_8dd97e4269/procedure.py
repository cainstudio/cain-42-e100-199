import math

def _mean(s):
    return sum(s) / len(s) if s else 0.0

def _se(s):
    if len(s) < 2:
        return 0.0
    m = sum(s) / len(s)
    v = sum((x - m) ** 2 for x in s) / (len(s) - 1)
    return math.sqrt(v / len(s))

def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, 'diag', g['diag_n']) if g['diag_n'] > 0 else None
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = list(api.targeted(diag['id'])[:n_t]) if n_t else []
    tries = 0
    while len(props) < g['n_prop'] and tries < 20 * max(1, g['n_prop']):
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        props.append(c)
    cands = props + ([parent] if g['preserve_parent'] else [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in range(len(cands))}
    stages = (g['s1'], g['s2'], g['s3'])
    z = g.get('race_z', 1.0)
    parent_s1 = None
    for k, n in enumerate(stages):
        n = max(n, 1)
        for i in alive:
            if n > len(scores[i]):
                scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: _mean(scores[i]) for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is None:
                if parent_s1 is None:
                    parent_s1 = _mean(api.score(parent, 'main', 0, n))
                ref = parent_s1
            else:
                ref = means[pidx]
            others = [means[i] for i in alive if i != pidx]
            if others and max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        leader = max(alive, key=lambda i: (means[i], -i))
        bound = means[leader] - z * _se(scores[leader])
        racing = [i for i in alive if i == leader or means[i] + z * _se(scores[i]) >= bound]
        nk = 1 if k == 2 else max(1, int(round(len(alive) * g['keep1' if k == 0 else 'keep2'])))
        racing = sorted(racing, key=lambda i: (-means[i], i))[:nk]
        alive = racing if racing else [leader]
    best = max(alive, key=lambda i: (_mean(scores[i]), -i))
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    nc = max(1, g['conf_n'])
    pc = api.score(parent, 'conf', 0, nc)
    bc = api.score(cands[best], 'conf', 0, nc)
    diffs = [b - p for b, p in zip(bc, pc)]
    if not diffs:
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    gain = sum(diffs) / len(diffs)
    dse = _se(diffs)
    sub = gain > g['accept_margin'] and gain > g.get('conf_z', 1.0) * dse
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}