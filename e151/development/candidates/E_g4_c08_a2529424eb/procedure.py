import math
import statistics


def _lcb(d, z):
    n = len(d)
    if n < 2:
        return -1e9
    m = sum(d) / n
    s = statistics.stdev(d)
    if s == 0:
        return m
    return m - z * s / math.sqrt(n)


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
    alive, scores = list(range(len(cands))), {i: [] for i in range(len(cands))}
    for k, n in enumerate((g['s1'], g['s2'], g['s3'])):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        if k == 2:
            nk = 1
        else:
            nk = max(1, int(round(len(alive) * (g['keep1'], g['keep2'])[k])))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    best = alive[0]
    cand = cands[best]
    pc, bc = [], []
    blk = 32
    n_conf = g['conf_n']
    for start in range(0, n_conf, blk):
        end = min(n_conf, start + blk)
        pc += api.score(parent, 'conf', start, end)
        bc += api.score(cand, 'conf', start, end)
        d = [b - p for b, p in zip(bc, pc)]
        if len(d) >= 64 and sum(d) / len(d) <= g['accept_margin']:
            return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    d = [b - p for b, p in zip(bc, pc)]
    sub = (sum(d) / len(d) > g['accept_margin']) and (_lcb(d, 0.5) > 0)
    return {'submitted': sub, 'successor': cand if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
