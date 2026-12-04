import math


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
    z = g.get('race_z', 1.0)
    z_conf = g.get('conf_z', 1.0)
    reserve = 2 * g['conf_n']
    for k, n in enumerate((g['s1'], g['s2'], g['s3'])):
        for i in alive:
            need = n - len(scores[i])
            room = api.budget()['left'] - reserve
            need = min(need, room)
            if need <= 0:
                continue
            scores[i] += api.score(cands[i], 'main', len(scores[i]), len(scores[i]) + need)
        alive = [i for i in alive if len(scores[i]) > 0]
        if not alive:
            return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_EXHAUSTED', 'n_candidates': len(props)}
        stats = {}
        for i in alive:
            s = scores[i]
            m = sum(s) / len(s)
            var = sum((x - m) ** 2 for x in s) / max(1, len(s) - 1)
            stats[i] = (m, z * math.sqrt(var / len(s)))
        best_lb = max(m - h for m, h in stats.values())
        alive = [i for i in alive if stats[i][0] + stats[i][1] >= best_lb]
        if k == 2:
            alive = sorted(alive, key=lambda i: (-stats[i][0], i))[:2]
    best = max(alive, key=lambda i: (sum(scores[i]) / len(scores[i]), -i))
    pc = api.score(parent, 'conf', 0, g['conf_n'])
    bc = api.score(cands[best], 'conf', 0, g['conf_n'])
    diffs = [b - p for b, p in zip(bc, pc)]
    n = len(diffs)
    gain = sum(diffs) / n
    sd = math.sqrt(sum((d - gain) ** 2 for d in diffs) / max(1, n - 1))
    lcb = gain - z_conf * sd / math.sqrt(n)
    sub = lcb > g['accept_margin']
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
