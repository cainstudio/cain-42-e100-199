import math
import statistics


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
    scores = {i: [] for i in alive}
    parent_s1 = None
    for k, n in enumerate((g['s1'], g['s2'], g['s3'])):
        for i in alive:
            need = n - len(scores[i])
            if need > 0:
                scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: (sum(scores[i]) / len(scores[i]) if scores[i] else float('-inf')) for i in alive}
        if k == 0 and g['early_abort'] > 0:
            if pidx is None:
                parent_s1 = sum(api.score(parent, 'main', 0, n)) / n
                ref = parent_s1
                others = [means[i] for i in alive]
            else:
                ref = means[pidx]
                others = [means[i] for i in alive if i != pidx]
            if others and max(others) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        ranked = sorted(alive, key=lambda i: (-means[i], i))
        if k < 2:
            top = ranked[0]
            def se(i, top=top):
                x = [a - b for a, b in zip(scores[i], scores[top])]
                return statistics.pstdev(x) / math.sqrt(len(x)) if len(x) > 1 else 0.0
            keep = [i for i in ranked if i == top or means[top] - means[i] < g['elim_z'] * se(i)]
            frac = (g['keep1'], g['keep2'])[k]
            cap = max(1, int(round(len(alive) * frac)))
            alive = keep[:cap]
        else:
            alive = ranked[:1]
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    pc = api.score(parent, 'conf', 0, g['conf_n'])
    bc = api.score(cands[best], 'conf', 0, g['conf_n'])
    gain = (sum(bc) - sum(pc)) / g['conf_n']
    sub = gain > g['accept_margin']
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
