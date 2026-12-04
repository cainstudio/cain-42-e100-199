import math
import oplib

def mech_halve(api, cands, screen_n, conf_n):
    idx = list(range(len(cands)))
    sums = {i: 0.0 for i in idx}
    counts = {i: 0 for i in idx}
    start = 0
    while len(idx) > 1:
        k = len(idx)
        if api.budget()['left'] < k * screen_n + 2 * conf_n:
            break
        for i in idx:
            u = api.score(cands[i], 'main', start, start + screen_n)
            sums[i] += sum(u)
            counts[i] += len(u)
        start += screen_n
        idx.sort(key=lambda i: -sums[i] / counts[i] if counts[i] else 0.0)
        idx = idx[:max(1, k // 2)]
    if not idx or counts[idx[0]] == 0:
        return None
    return cands[idx[0]]

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return oplib.g1_Coff1_mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = oplib.g1_Coff1_mech_build_candidates(api, parent, d['id'], g['n_cand'])
    best = mech_halve(api, cands, g['screen_n'], g['conf_n'])
    if best is None:
        return oplib.g1_Coff1_mech_no_budget(len(cands))
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return oplib.g1_Coff1_mech_no_budget(len(cands))
    sub = oplib.g1_Coff1_mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
