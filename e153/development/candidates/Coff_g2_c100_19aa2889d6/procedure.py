import math
import statistics

def mech_no_budget(n):
    '''Return the no_budget outcome record for n candidates.'''
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    '''Targeted repairs for the diagnosed failure, padded with sigma 0.2 jitter, truncated to n_cand.'''
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_halving(api, cands, n0, n1, keep, reserve):
    '''Successive halving on main tasks: every candidate gets n0 tasks, the top keep get n1 more, ranked by pooled mean; stops before the reserve is threatened.'''
    data = {}
    for i, c in enumerate(cands):
        if api.budget()['left'] < n0 + reserve:
            break
        data[i] = list(api.score(c, 'main', 0, n0))
    if not data:
        return []
    alive = sorted(data, key=lambda i: -sum(data[i]) / len(data[i]))[:keep]
    for i in alive:
        if api.budget()['left'] < n1 + reserve:
            break
        data[i] += list(api.score(cands[i], 'main', n0, n0 + n1))
    ranked = sorted(alive, key=lambda i: -sum(data[i]) / len(data[i]))
    return [(sum(data[i]) / len(data[i]), cands[i]) for i in ranked]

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
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'n0': 30, 'n1': 30, 'keep': 4, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    cn = g['conf_n']
    reserve = 2 * cn
    if api.budget()['left'] < g['diag_n'] + g['n0'] + reserve:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    ranked = mech_halving(api, cands, g['n0'], g['n1'], g['keep'], reserve)
    if not ranked:
        return mech_no_budget(len(cands))
    best = ranked[0][1]
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
