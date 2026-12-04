import math
import statistics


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
    conf_n = g['conf_n']
    pc = api.score(parent, 'conf', 0, conf_n)
    bc = api.score(cands[best], 'conf', 0, conf_n)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / conf_n
    sd = statistics.pstdev(diffs) if len(diffs) > 1 else 0.0
    se = sd / math.sqrt(conf_n)
    z = g.get('z', 1.0)
    tol = g.get('reg_tol', 0.1)
    reg_cap = g.get('reg_n', 16)
    reg_n = min(reg_cap, api.budget()['left'] // 2)
    if reg_n < 4:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_BUDGET_FOR_GUARD', 'n_candidates': len(props)}
    start = g['diag_n']
    rp = api.score(parent, 'diag', start, start + reg_n)
    rb = api.score(cands[best], 'diag', start, start + reg_n)
    rd = [b - p for b, p in zip(rb, rp)]
    reg_ok = min(rd) > -tol and sum(rd) / reg_n > -tol / 2
    sub = (gain - z * se > g['accept_margin']) and reg_ok
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
