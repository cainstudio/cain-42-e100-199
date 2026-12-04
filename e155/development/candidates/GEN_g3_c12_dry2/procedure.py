import math
import statistics


def research(g, api):
    n1 = max(1, int(g.get('s1', 4)))
    n2 = max(n1, int(g.get('s2', 8)))
    n3 = max(n2, int(g.get('s3', 16)))
    n_prop = max(0, int(g.get('n_prop', 8)))
    conf_n = max(1, int(g.get('conf_n', 16)))
    parent = api.parent()
    diag_n = int(g.get('diag_n', 0))
    diag = api.diagnose(parent, 'diag', diag_n) if diag_n > 0 else None
    n_t = int(round(n_prop * g.get('frac_targeted', 0.0))) if diag else 0
    props = list(api.targeted(diag['id'])[:n_t]) if n_t > 0 else []
    tries = 0
    while len(props) < n_prop and tries < 20 * max(1, n_prop):
        tries += 1
        c = api.jitter(parent, g.get('sigma', 0.1), genes=True, p_gene=g.get('p_gene', 0.35))
        div = g.get('diversity', 0.0)
        if div and any(api.dist(c, q) < div for q in props):
            continue
        props.append(c)
    preserve = bool(g.get('preserve_parent', True))
    cands = props + ([parent] if preserve else [])
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    pidx = len(cands) - 1 if preserve else None
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    early = g.get('early_abort', 0.0)
    for k, n in enumerate((n1, n2, n3)):
        for i in alive:
            need = n - len(scores[i])
            if need > 0:
                scores[i] += list(api.score(cands[i], 'main', len(scores[i]), n))
        means = {i: (sum(scores[i]) / len(scores[i]) if scores[i] else float('-inf')) for i in alive}
        if k == 0 and early > 0 and alive:
            if pidx is None:
                ps = list(api.score(parent, 'main', 0, n1))
                ref = sum(ps) / max(1, len(ps))
                others = [means[i] for i in alive]
            else:
                ref = means[pidx]
                others = [means[i] for i in alive if i != pidx]
            if others and max(others) < ref + early:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        ranked = sorted(alive, key=lambda i: (-means[i], i))
        if k < 2 and ranked:
            top = ranked[0]
            def se(i, top=top):
                x = [a - b for a, b in zip(scores[i], scores[top])]
                return statistics.pstdev(x) / math.sqrt(len(x)) if len(x) > 1 else 0.0
            elim_z = g.get('elim_z', 1.0)
            keep = [i for i in ranked if i == top or means[top] - means[i] < elim_z * se(i)]
            frac = (g.get('keep1', 0.5), g.get('keep2', 0.5))[k]
            cap = max(1, int(round(len(alive) * frac)))
            alive = keep[:cap] if keep else [top]
        else:
            alive = ranked[:1]
    if not alive:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': len(props)}
    best = alive[0]
    if pidx is not None and best == pidx:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    pc = list(api.score(parent, 'conf', 0, conf_n))
    bc = list(api.score(cands[best], 'conf', 0, conf_n))
    gain = (sum(bc) - sum(pc)) / conf_n
    sub = gain > g.get('accept_margin', 0.0)
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
