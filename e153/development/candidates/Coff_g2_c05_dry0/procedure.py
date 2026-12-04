import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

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
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'stage2_n': 20, 'keep': 3, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    need = g['diag_n'] + g['n_cand'] * g['screen_n'] + g['keep'] * g['stage2_n'] + 2 * g['conf_n']
    if api.budget()['left'] < need:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    stats = []
    for c in cands:
        u = api.score(c, 'main', 0, g['screen_n'])
        stats.append([sum(u), len(u), c])
    stats.sort(key=lambda s: -s[0] / s[1])
    top = stats[:g['keep']]
    s2 = g['screen_n'] + g['stage2_n']
    for s in top:
        u = api.score(s[2], 'main', g['screen_n'], s2)
        s[0] += sum(u)
        s[1] += len(u)
    top.sort(key=lambda s: -s[0] / s[1])
    best = top[0][2]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
