import math
import statistics
import oplib

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 2.0, 'screen_n': 20, 'conf_n': 60, 'n_cand': 12, 'diag_n': 20, 'k_finalists': 3, 'stage2_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    need = g['diag_n'] + g['n_cand'] * g['screen_n'] + g['k_finalists'] * g['stage2_n'] + 2 * g['conf_n']
    if api.budget()['left'] < need:
        return oplib.g1_Coff1_mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = oplib.g1_Coff1_mech_build_candidates(api, parent, d['id'], g['n_cand'])
    screened = []
    for c in cands:
        u = api.score(c, 'main', 0, g['screen_n'])
        screened.append((list(u), c))
    screened.sort(key=lambda t: -(sum(t[0]) / len(t[0])))
    finalists = screened[:g['k_finalists']]
    ranked = []
    for u1, c in finalists:
        u2 = api.score(c, 'main', g['screen_n'], g['screen_n'] + g['stage2_n'])
        allu = u1 + list(u2)
        ranked.append((sum(allu) / len(allu), c))
    ranked.sort(key=lambda t: -t[0])
    best = ranked[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return oplib.g1_Coff1_mech_no_budget(len(cands))
    sub = oplib.g1_Coff1_mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
