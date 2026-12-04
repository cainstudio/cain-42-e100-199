import math
import statistics

def mech_no_budget(n):
    '''Return the no_budget outcome record for n candidates.'''
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    '''Targeted repairs for the diagnosed failure, keeping only configs distinct from those already kept, then padded with alternating sigma 0.1 and 0.3 jitter, deduplicated, truncated to n_cand.'''
    cands = []
    for c in list(api.targeted(diag_id, parent)):
        if all(api.dist(c, k) > 1e-6 for k in cands):
            cands.append(c)
    sigmas = [0.1, 0.3]
    i = 0
    tries = 0
    while len(cands) < n_cand and tries < 10 * n_cand:
        s = sigmas[i % 2]
        c = api.jitter(parent, s, True, 0.35)
        tries += 1
        i += 1
        if all(api.dist(c, k) > 1e-6 for k in cands):
            cands.append(c)
    return cands[:n_cand]

def mech_screen(api, cands, screen_n, conf_n):
    '''Single-stage screen on main tasks; stops early when remaining budget cannot cover screen plus confirmation.'''
    scored = []
    for c in cands:
        if api.budget()['left'] < screen_n + 2 * conf_n:
            break
        u = api.score(c, 'main', 0, screen_n)
        scored.append((sum(u) / len(u), c))
    return scored

def mech_paired_confirm(api, parent, best, cn, accept_margin, conf_z):
    '''Paired confirmation: accept only if mean gain exceeds accept_margin plus conf_z times the standard error of the paired differences.'''
    pc = api.score(parent, 'conf', 0, cn)
    bc = api.score(best, 'conf', 0, cn)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / cn
    se = statistics.pstdev(diffs) / math.sqrt(cn) if cn > 1 else 0.0
    if se <= 0:
        se = 1e-9
    return gain > accept_margin + conf_z * se

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    scored = mech_screen(api, cands, g['screen_n'], g['conf_n'])
    if not scored:
        return mech_no_budget(len(cands))
    scored.sort(key=lambda t: -t[0])
    best = scored[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g.get('conf_z', 1.0))
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
