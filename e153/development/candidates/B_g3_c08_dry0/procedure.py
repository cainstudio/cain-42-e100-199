import math
import random

def _mean(x):
    return sum(x) / len(x) if x else float('-inf')

def _se(x):
    n = len(x)
    if n < 2:
        return float('inf')
    m = _mean(x)
    v = sum((a - m) ** 2 for a in x) / (n - 1)
    return math.sqrt(v / n)

def mech_dedupe(api, cands, min_dist=0.05, max_tries=40):
    kept = []
    for c in cands:
        if all(api.dist(c, k) >= min_dist for k in kept):
            kept.append(c)
    return kept

def mech_build_candidates(api, parent):
    cands = [parent]
    try:
        d = api.diagnose(parent, 'main', 20)
        cands += list(api.targeted(d['id'], parent))[:6]
    except Exception:
        pass
    cands = mech_dedupe(api, cands)
    tries = 0
    while len(cands) < 16 and tries < 200:
        tries += 1
        c = api.jitter(parent, 0.2, True, 0.35)
        if all(api.dist(c, k) >= 0.05 for k in cands):
            cands.append(c)
    while len(cands) < 16:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands

def mech_halving_bracket(api, cands, scores, alive, stage_n):
    while len(alive) > 2:
        for i in alive:
            start = len(scores[i])
            scores[i] += list(api.score(cands[i], 'main', start, start + stage_n))
        alive.sort(key=lambda i: -_mean(scores[i]))
        alive = alive[:max(2, len(alive) // 2)]
        stage_n *= 2
    return alive

def mech_finalists(scores, alive):
    finalists = [alive[0]]
    if len(alive) >= 2:
        a, b = alive[0], alive[1]
        tol = max(_se(scores[a]), _se(scores[b]))
        if abs(_mean(scores[a]) - _mean(scores[b])) < tol:
            finalists = [a, b]
    return finalists

def mech_confirm(api, parent, cands, finalists, conf_n, accept_margin):
    left = api.budget()['left']
    n_conf = min(conf_n, max(1, left // (len(finalists) + 1)))
    base = list(api.score(parent, 'conf', 0, n_conf))
    best_gain = None
    best_cfg = None
    for i in finalists:
        s = list(api.score(cands[i], 'conf', 0, n_conf))
        gains = [x - y for x, y in zip(s, base)]
        g_i = _mean(gains)
        if best_gain is None or g_i > best_gain:
            best_gain = g_i
            best_cfg = cands[i]
    if best_gain is not None and best_gain > accept_margin and best_cfg is not parent:
        return {'submitted': True, 'successor': best_cfg, 'outcome': 'CONFIRMED', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(cands)}

def research(g, api):
    conf_n = 40
    accept_margin = 0.0
    try:
        parent = api.parent()
        cands = mech_build_candidates(api, parent)
        scores = {i: [] for i in range(len(cands))}
        alive = list(range(len(cands)))
        alive = mech_halving_bracket(api, cands, scores, alive, 8)
        if not alive:
            return {'submitted': False, 'successor': None, 'outcome': 'NO_SURVIVOR', 'n_candidates': len(cands)}
        finalists = mech_finalists(scores, alive)
        return mech_confirm(api, parent, cands, finalists, conf_n, accept_margin)
    except Exception as e:
        if 'BudgetExceeded' in repr(e):
            return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_EXHAUSTED', 'n_candidates': 0}
        raise
