import math
import statistics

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
    cands = props + ([parent] if g['preserve_parent'] else [])
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    stages = (g['s1'], g['s2'], g['s3'])
    z = g.get('z', 1.0)
    parent_s1 = None
    for k, n in enumerate(stages):
        if n <= 0:
            continue
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: (sum(scores[i]) / len(scores[i])) if scores[i] else 0.0 for i in alive}
        se = {i: (statistics.pstdev(scores[i]) / math.sqrt(len(scores[i]))) if len(scores[i]) > 1 else 0.0 for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is None and parent_s1 is None:
                ps = api.score(parent, 'main', 0, n)
                parent_s1 = sum(ps) / len(ps) if ps else 0.0
            ref = means[pidx] if pidx is not None else parent_s1
            others = [v for i, v in means.items() if i != pidx]
            if others and max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        if k == 2:
            alive = sorted(alive, key=lambda i: (-means[i], i))[:1]
        else:
            keep_k = g['keep1'] if k == 0 else g['keep2']
            cap = max(1, int(round(len(alive) * keep_k)))
            lcb_best = max(means[i] - z * se[i] for i in alive)
            surv = [i for i in alive if means[i] + z * se[i] >= lcb_best]
            alive = sorted(surv, key=lambda i: (-means[i], i))[:cap]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    pc = api.score(parent, 'conf', 0, g['conf_n'])
    bc = api.score(cands[best], 'conf', 0, g['conf_n'])
    gain = (sum(bc) - sum(pc)) / g['conf_n']
    sub = gain > g['accept_margin']
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
