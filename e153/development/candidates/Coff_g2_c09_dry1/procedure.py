import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_halve(api, cands, n0, n1, keep, conf_n):
    scored = []
    for c in cands:
        if api.budget()['left'] < n0 + keep * (n1 - n0) + 2 * conf_n:
            break
        u = api.score(c, 'main', 0, n0)
        scored.append([sum(u) / len(u), c])
    scored.sort(key=lambda t: -t[0])
    out = []
    for m, c in scored[:keep]:
        if api.budget()['left'] < (n1 - n0) + 2 * conf_n:
            break
        u = api.score(c, 'main', n0, n1)
        out.append(((m * n0 + sum(u)) / n1, c))
    out.sort(key=lambda t: -t[0])
    return out

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.645, 'n0': 20, 'n1': 60, 'keep': 4, 'conf_n': 80, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n'] + g['n0']:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    ranked = mech_halve(api, cands, g['n0'], g['n1'], g['keep'], g['conf_n'])
    if not ranked:
        return mech_no_budget(len(cands))
    best = ranked[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    pc = api.score(parent, 'conf', 0, cn)
    bc = api.score(best, 'conf', 0, cn)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / cn
    se = statistics.pstdev(diffs) / math.sqrt(cn) if cn > 1 else 0.0
    if se <= 0:
        se = 1e-9
    sub = gain > g['accept_margin'] + g['conf_z'] * se
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
