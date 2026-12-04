import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_successive_screen(api, cands, s1_n, keep, s2_n, reserve):
    stage1 = []
    for c in cands:
        if api.budget()['left'] < s1_n + reserve:
            break
        stage1.append((api.score(c, 'main', 0, s1_n), c))
    stage1.sort(key=lambda t: -(sum(t[0]) / len(t[0])))
    out = []
    for u1, c in stage1[:keep]:
        if api.budget()['left'] < s2_n + reserve:
            break
        u2 = api.score(c, 'main', s1_n, s1_n + s2_n)
        u = list(u1) + list(u2)
        out.append((sum(u) / len(u), c))
    out.sort(key=lambda t: -t[0])
    return out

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
    defaults = {'accept_margin': 0.0, 'conf_z': 1.645, 'screen_n': 20, 'stage2_n': 40, 'keep': 3, 'conf_n': 60, 'n_cand': 16, 'diag_n': 20, 'reserve': 0}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    cn = g['conf_n']
    if api.budget()['left'] < g['diag_n'] + g['screen_n'] + g['keep'] * g['stage2_n'] + 2 * cn:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    scored = mech_successive_screen(api, cands, g['screen_n'], g['keep'], g['stage2_n'], g['reserve'])
    if not scored:
        return mech_no_budget(len(cands))
    best = scored[0][1]
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
