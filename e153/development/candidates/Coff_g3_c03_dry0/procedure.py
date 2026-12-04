import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_halve(api, cands, s1, s2, k, reserve):
    scored = []
    for c in cands:
        if api.budget()['left'] < s1 + reserve:
            break
        u = api.score(c, 'main', 0, s1)
        scored.append([sum(u) / len(u), c, len(u)])
    if not scored:
        return None
    scored.sort(key=lambda t: -t[0])
    top = scored[:k]
    for t in top:
        if api.budget()['left'] < s2 + reserve:
            break
        u = api.score(t[1], 'main', s1, s1 + s2)
        n1 = t[2]
        t[0] = (t[0] * n1 + sum(u)) / (n1 + len(u))
        t[2] = n1 + len(u)
    top.sort(key=lambda t: -t[0])
    return top[0][1]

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
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'stage2_n': 40, 'k': 3, 'conf_n': 40, 'n_cand': 16, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    cn = g['conf_n']
    if api.budget()['left'] < g['diag_n'] + g['screen_n'] + 2 * cn:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    best = mech_halve(api, cands, g['screen_n'], g['stage2_n'], g['k'], 2 * cn)
    if best is None:
        return mech_no_budget(len(cands))
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g.get('conf_z', 1.0))
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
