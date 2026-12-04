import math
import statistics
import oplib

def mech_halving(api, cands, n0, n1, keep, conf_n):
    data = {}
    for i, c in enumerate(cands):
        if api.budget()['left'] < n0 + 2 * conf_n:
            break
        data[i] = list(api.score(c, 'main', 0, n0))
    if not data:
        return []
    alive = sorted(data, key=lambda i: -sum(data[i]) / len(data[i]))[:keep]
    for i in alive:
        if api.budget()['left'] < (n1 - n0) + 2 * conf_n:
            break
        data[i] += list(api.score(cands[i], 'main', n0, n1))
    ranked = sorted([i for i in alive if len(data[i]) == n1], key=lambda i: -sum(data[i]) / len(data[i]))
    return [(sum(data[i]) / len(data[i]), cands[i]) for i in ranked]

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'n0': 20, 'n1': 60, 'keep': 4, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return oplib.g1_Coff1_mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = oplib.g1_Coff1_mech_build_candidates(api, parent, d['id'], g['n_cand'])
    ranked = mech_halving(api, cands, g['n0'], g['n1'], g['keep'], g['conf_n'])
    if not ranked:
        return oplib.g1_Coff1_mech_no_budget(len(cands))
    best = ranked[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return oplib.g1_Coff1_mech_no_budget(len(cands))
    sub = oplib.g1_Coff1_mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g.get('conf_z', 1.0))
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
