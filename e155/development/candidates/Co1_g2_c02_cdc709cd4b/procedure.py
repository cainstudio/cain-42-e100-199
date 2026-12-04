import math
import random

def lcb_score(sc, z):
    if len(sc) < 2:
        return sum(sc) / max(1, len(sc))
    m = sum(sc) / len(sc)
    v = sum((x - m) ** 2 for x in sc) / (len(sc) - 1)
    return m - z * math.sqrt(v / len(sc))

def research(g, api):
    z = g.get('lcb_z', 0.5)
    n_init = g.get('n_init', 12)
    chunk = g.get('stage_n', 8)
    conf_n = g.get('conf_n', 20)
    parent = api.parent()
    cands = [parent]
    try:
        did = api.diagnose(parent, 'diag', g.get('diag_n', 6))['id']
        cands += list(api.targeted(did, parent))
    except Exception:
        pass
    while len(cands) < n_init:
        cands.append(api.jitter(parent, g.get('sigma', 0.2)))
    cands = cands[:n_init]
    scores = [[] for _ in cands]
    alive = list(range(len(cands)))
    ptr = 0
    try:
        while len(alive) > 1:
            cost = len(alive) * chunk
            if api.budget()['left'] < cost + 2 * conf_n:
                break
            for i in alive:
                scores[i] += list(api.score(cands[i], 'main', ptr, ptr + chunk))
            ptr += chunk
            alive = sorted(alive, key=lambda i: (-lcb_score(scores[i], z), i))[:max(1, len(alive) // 2)]
        ranked = sorted(range(len(cands)), key=lambda i: (-lcb_score(scores[i], z), i))
        best = ranked[0]
        if best == 0 or api.budget()['left'] < 2 * conf_n:
            return {'submitted': False, 'successor': None, 'outcome': 'no_confirmed_improvement', 'n_candidates': len(cands)}
        cb = list(api.score(cands[best], 'conf', 0, conf_n))
        pb = list(api.score(parent, 'conf', 0, conf_n))
        d = [a - b for a, b in zip(cb, pb)]
        if lcb_score(d, z) > 0:
            return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'paired_check_failed', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
