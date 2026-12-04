import math
def _mean(v):
    return sum(v) / len(v) if v else 0.0
def mech_diverse_candidates(api, parent, sigma, k, pool_mult=2):
    pool = [api.jitter(parent, sigma) for _ in range(max(k, pool_mult * k))]
    chosen = []
    anchors = [parent]
    while len(chosen) < k and pool:
        best_i = max(range(len(pool)), key=lambda i: min(api.dist(pool[i], a) for a in anchors))
        c = pool.pop(best_i)
        chosen.append(c)
        anchors.append(c)
    return chosen
def research(g, api):
    parent = api.parent()
    cands = []
    try:
        d = api.diagnose(parent, 'main', 20)
        cands += list(api.targeted(d['id'], parent))[:6]
    except Exception:
        pass
    cands += mech_diverse_candidates(api, parent, 0.1, 6)
    n_screen = 10
    if api.budget()['left'] < n_screen * (len(cands) + 1) + 60:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_low', 'n_candidates': len(cands)}
    base = _mean(api.score(parent, 'diag', 0, n_screen))
    scored = []
    for c in cands:
        try:
            s = _mean(api.score(c, 'diag', 0, n_screen)) - base
            scored.append((s, c))
        except Exception:
            continue
    scored.sort(key=lambda t: -t[0])
    finalists = [c for s, c in scored[:2] if s > 0]
    if not finalists or api.budget()['left'] < 30 * (len(finalists) + 1):
        return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
    pbase = _mean(api.score(parent, 'conf', 0, 30))
    best, best_gain = None, 0.0
    for c in finalists:
        gain = _mean(api.score(c, 'conf', 0, 30)) - pbase
        if gain > best_gain:
            best, best_gain = c, gain
    if best is None:
        return {'submitted': False, 'successor': None, 'outcome': 'failed_confirmation', 'n_candidates': len(cands)}
    return {'submitted': True, 'successor': best, 'outcome': 'promoted', 'n_candidates': len(cands)}
