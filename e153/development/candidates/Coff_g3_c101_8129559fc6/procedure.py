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

def mech_successive_halving(api, cands, n1, n2, keep, reserve):
    '''Screen all candidates on main[0:n1]; extend the top keep on main[n1:n1+n2]; rank by pooled mean.'''
    stats = []
    for c in cands:
        if api.budget()['left'] < n1 + reserve:
            break
        u = api.score(c, 'main', 0, n1)
        stats.append([sum(u) / len(u), c, list(u)])
    if not stats:
        return []
    stats.sort(key=lambda s: -s[0])
    out = []
    for s in stats[:keep]:
        if api.budget()['left'] < n2 + reserve:
            out.append((s[0], s[1]))
            continue
        u2 = api.score(s[1], 'main', n1, n1 + n2)
        allu = s[2] + list(u2)
        out.append((sum(allu) / len(allu), s[1]))
    out.sort(key=lambda t: -t[0])
    return out

def mech_paired_confirm(api, parent, best, cn, accept_margin, conf_z):
    '''Paired confirmation on conf pool: accept only if mean gain exceeds accept_margin plus conf_z times the standard error of the paired differences.'''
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
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    cn = g['conf_n']
    scored = mech_successive_halving(api, cands, g['screen_n'], g['stage2_n'], g['keep'], 2 * cn)
    if not scored:
        return mech_no_budget(len(cands))
    best = scored[0][1]
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g.get('conf_z', 1.0))
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
