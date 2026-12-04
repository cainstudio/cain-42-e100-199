"""CAIN-42 E152 operator library (generated; read-only in the sandbox)."""


import math
import random

def g2_B2_mean(x):
    return sum(x) / len(x) if x else float('-inf')

def g2_B2_se(x):
    n = len(x)
    if n < 2:
        return float('inf')
    m = g2_B2_mean(x)
    v = sum(((a - m) ** 2 for a in x)) / (n - 1)
    return math.sqrt(v / n)

def g2_B2_mech_build_candidates(api, parent):
    """Seed candidates: parent, up to 6 targeted repairs from a main-pool diagnosis, then jitter to 16."""
    cands = [parent]
    try:
        d = api.diagnose(parent, 'main', 20)
        cands += list(api.targeted(d['id'], parent))[:6]
    except Exception:
        pass
    while len(cands) < 16:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands

def g2_B2_mech_halving_bracket(api, cands, scores, alive, stage_n):
    """Successive halving with doubling stage lengths; keep top half (min 2) each round."""
    while len(alive) > 2:
        for i in alive:
            start = len(scores[i])
            scores[i] += list(api.score(cands[i], 'main', start, start + stage_n))
        alive.sort(key=lambda i: -g2_B2_mean(scores[i]))
        alive = alive[:max(2, len(alive) // 2)]
        stage_n *= 2
    return alive

def g2_B2_mech_finalists(scores, alive):
    """Top survivor, plus runner-up when the top two are within the larger standard error."""
    finalists = [alive[0]]
    if len(alive) >= 2:
        a, b = (alive[0], alive[1])
        tol = max(g2_B2_se(scores[a]), g2_B2_se(scores[b]))
        if abs(g2_B2_mean(scores[a]) - g2_B2_mean(scores[b])) < tol:
            finalists = [a, b]
    return finalists

def g2_B2_mech_confirm(api, parent, cands, finalists, conf_n, accept_margin):
    """Budget-aware confirmation on conf pool; accept best finalist only if gain beats margin and is not parent."""
    left = api.budget()['left']
    n_conf = min(conf_n, max(1, left // (len(finalists) + 1)))
    base = list(api.score(parent, 'conf', 0, n_conf))
    best_gain = None
    best_cfg = None
    for i in finalists:
        s = list(api.score(cands[i], 'conf', 0, n_conf))
        gains = [x - y for x, y in zip(s, base)]
        g_i = g2_B2_mean(gains)
        if best_gain is None or g_i > best_gain:
            best_gain = g_i
            best_cfg = cands[i]
    if best_gain is not None and best_gain > accept_margin and (best_cfg is not parent):
        return {'submitted': True, 'successor': best_cfg, 'outcome': 'CONFIRMED', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(cands)}
