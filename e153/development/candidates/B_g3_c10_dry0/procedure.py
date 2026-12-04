import math
import oplib

def _se(x):
    n = len(x)
    if n < 2:
        return float('inf')
    m = sum(x) / n
    v = sum((a - m) ** 2 for a in x) / (n - 1)
    return math.sqrt(v / n)

def mech_confirm_lcb(api, parent, cands, finalists, conf_n, accept_margin, z):
    left = api.budget()['left']
    n_conf = min(conf_n, max(1, left // (len(finalists) + 1)))
    base = list(api.score(parent, 'conf', 0, n_conf))
    best_lcb = None
    best_cfg = None
    for i in finalists:
        s = list(api.score(cands[i], 'conf', 0, n_conf))
        gains = [x - y for x, y in zip(s, base)]
        g = sum(gains) / len(gains) if gains else float('-inf')
        lcb = g - z * _se(gains)
        if best_lcb is None or lcb > best_lcb:
            best_lcb = lcb
            best_cfg = cands[i]
    if best_lcb is not None and best_lcb > accept_margin and best_cfg is not parent:
        return {'submitted': True, 'successor': best_cfg, 'outcome': 'CONFIRMED', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(cands)}

def research(g, api):
    conf_n = 40
    accept_margin = 0.0
    z = 1.0
    try:
        parent = api.parent()
        cands = oplib.g2_B2_mech_build_candidates(api, parent)
        scores = {i: [] for i in range(len(cands))}
        alive = list(range(len(cands)))
        alive = oplib.g2_B2_mech_halving_bracket(api, cands, scores, alive, 8)
        if not alive:
            return {'submitted': False, 'successor': None, 'outcome': 'NO_SURVIVOR', 'n_candidates': len(cands)}
        finalists = oplib.g2_B2_mech_finalists(scores, alive)
        return mech_confirm_lcb(api, parent, cands, finalists, conf_n, accept_margin, z)
    except Exception as e:
        if 'BudgetExceeded' in repr(e):
            return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_EXHAUSTED', 'n_candidates': 0}
        raise
