import math
import random

def _mean(x):
    return sum(x) / len(x) if x else 0.0

def _se(x):
    n = len(x)
    if n < 2:
        return 1.0
    m = _mean(x)
    v = sum((a - m) ** 2 for a in x) / (n - 1)
    return math.sqrt(v / n)

def _left(api):
    try:
        return api.budget()['left']
    except Exception:
        return 0

def mech_halving_bracket(api, cands, scores, alive, stage_n):
    while len(alive) > 2:
        for i in alive:
            start = len(scores[i])
            scores[i] += list(api.score(cands[i], 'main', start, start + stage_n))
        alive.sort(key=lambda i: -(_mean(scores[i]) - _se(scores[i])))
        alive = alive[:max(2, len(alive) // 2)]
        stage_n *= 2
    return alive

def research(g, api):
    parent = api.parent()
    cands = [parent]
    try:
        d = api.diagnose(parent, 'diag', 40)
        cands += list(api.targeted(d['id'], parent))[:6]
    except Exception:
        pass
    for _ in range(6):
        cands.append(api.jitter(parent, 0.2))
    scores = [[] for _ in cands]
    alive = list(range(len(cands)))
    try:
        alive = mech_halving_bracket(api, cands, scores, alive, 8)
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error_in_bracket', 'n_candidates': len(cands)}
    if not alive:
        return {'submitted': False, 'successor': None, 'outcome': 'no_survivor', 'n_candidates': len(cands)}
    best = max(alive, key=lambda i: _mean(scores[i]))
    if best == 0 or _left(api) < 60:
        return {'submitted': False, 'successor': None, 'outcome': 'parent_kept_or_low_budget', 'n_candidates': len(cands)}
    try:
        pc = list(api.score(parent, 'conf', 0, 30))
        bc = list(api.score(cands[best], 'conf', 0, 30))
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'confirm_failed', 'n_candidates': len(cands)}
    diff = _mean(bc) - _mean(pc)
    margin = math.sqrt(_se(bc) ** 2 + _se(pc) ** 2)
    if diff > margin:
        return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'not_significant', 'n_candidates': len(cands)}
