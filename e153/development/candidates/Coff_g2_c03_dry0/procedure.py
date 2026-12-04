import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_halving(api, cands, r0, r1, conf_n):
    rec = [[c, []] for c in cands]
    start = 0
    n_round = r0
    while True:
        for it in rec:
            if api.budget()['left'] < n_round + 2 * conf_n:
                out = [(sum(x[1]) / len(x[1]), x[0]) for x in rec if x[1]]
                out.sort(key=lambda t: -t[0])
                return out
            it[1].extend(api.score(it[0], 'main', start, start + n_round))
        start += n_round
        rec.sort(key=lambda x: -sum(x[1]) / len(x[1]))
        if len(rec) <= 1:
            break
        rec = rec[:max(1, len(rec) // 2)]
        n_round = r1
    out = [(sum(x[1]) / len(x[1]), x[0]) for x in rec]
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
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'r0': 10, 'r1': 10, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    scored = mech_halving(api, cands, g['r0'], g['r1'], g['conf_n'])
    if not scored:
        return mech_no_budget(len(cands))
    best = scored[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g.get('conf_z', 1.0))
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
