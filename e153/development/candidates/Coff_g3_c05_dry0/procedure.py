import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_halving(api, cands, screen_n, keep_k, conf_n):
    scored = []
    for c in cands:
        if api.budget()['left'] < screen_n + keep_k * screen_n + 2 * conf_n:
            break
        u = api.score(c, 'main', 0, screen_n)
        scored.append((sum(u) / len(u), c))
    scored.sort(key=lambda t: -t[0])
    final = []
    for _, c in scored[:keep_k]:
        if api.budget()['left'] < screen_n + 2 * conf_n:
            break
        u2 = api.score(c, 'main', screen_n, 2 * screen_n)
        u1 = [x for x in api.score(c, 'main', 0, screen_n)] if False else None
        final.append((sum(u2) / len(u2), c))
    final.sort(key=lambda t: -t[0])
    return final

def mech_paired_confirm(api, parent, best, cn, accept_margin, conf_z):
    pc = api.score(parent, 'conf', 0, cn)
    bc = api.score(best, 'conf', 0, cn)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / cn
    se = statistics.pstdev(diffs) / math.sqrt(cn) if cn > 1 else 0.0
    if se <= 0:
        se = 1e-9
    return gain > accept_margin + conf_z * se

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20, 'keep_k': 3}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    final = mech_halving(api, cands, g['screen_n'], g['keep_k'], g['conf_n'])
    if not final:
        return mech_no_budget(len(cands))
    best = final[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g.get('conf_z', 1.0))
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
