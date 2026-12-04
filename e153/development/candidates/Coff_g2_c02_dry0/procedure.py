import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_screen(api, cands, screen_n, conf_n):
    scored = []
    for c in cands:
        if api.budget()['left'] < screen_n + 2 * conf_n:
            break
        u = api.score(c, 'main', 0, screen_n)
        scored.append([sum(u), len(u), c])
    return scored

def mech_halve(api, scored, keep, start, extra_n, reserve):
    top = sorted(scored, key=lambda t: -t[0] / t[1])[:keep]
    for t in top:
        if api.budget()['left'] < extra_n + reserve:
            break
        u = api.score(t[2], 'main', start, start + extra_n)
        t[0] += sum(u)
        t[1] += len(u)
    return sorted(scored, key=lambda t: -t[0] / t[1])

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
    defaults = {'accept_margin': 0.0, 'conf_z': 1.645, 'screen_n': 20, 'conf_n': 60, 'n_cand': 16, 'diag_n': 20, 'keep': 3, 'extra_n': 40}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    cn = g['conf_n']
    if api.budget()['left'] < g['diag_n'] + 2 * cn:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    scored = mech_screen(api, cands, g['screen_n'], cn)
    if not scored:
        return mech_no_budget(len(cands))
    scored = mech_halve(api, scored, g['keep'], g['screen_n'], g['extra_n'], 2 * cn)
    best = scored[0][2]
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
