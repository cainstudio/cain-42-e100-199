import math
import statistics

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    no_budget = lambda n: {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = list(api.targeted(d['id'], parent))
    while len(cands) < g['n_cand']:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    cands = cands[:g['n_cand']]
    scored = []
    for c in cands:
        if api.budget()['left'] < g['screen_n'] + 2 * g['conf_n']:
            break
        u = api.score(c, 'main', 0, g['screen_n'])
        scored.append((sum(u) / len(u), c))
    if not scored:
        return no_budget(len(cands))
    scored.sort(key=lambda t: -t[0])
    best = scored[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return no_budget(len(cands))
    pc = api.score(parent, 'conf', 0, cn)
    bc = api.score(best, 'conf', 0, cn)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / cn
    se = statistics.pstdev(diffs) / math.sqrt(cn) if cn > 1 else 0.0
    if se <= 0:
        se = 1e-9
    sub = gain > g['accept_margin'] + g.get('conf_z', 1.0) * se
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
