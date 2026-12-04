import math
def research(g, api):
    parent = api.parent()
    n = 20
    cands = [parent] + [api.jitter(parent, 0.2) for _ in range(6)]
    scored = []
    for c in cands:
        if api.budget()['left'] < n: break
        try: u = api.score(c, 'main', 0, n)
        except Exception: break
        scored.append((sum(u)/len(u), c))
    if not scored: return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    scored.sort(key=lambda t: t[0], reverse=True)
    top = [c for _, c in scored[:2] if c is not parent]
    if not top: return {'submitted': False, 'successor': None, 'outcome': 'no_candidate', 'n_candidates': len(cands)}
    if api.budget()['left'] < 2*n + 1: top = top[:1]
    try: pu = api.score(parent, 'conf', 0, n)
    except Exception: return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    best = None; best_z = 0.0
    for c in top:
        if api.budget()['left'] < n: break
        try: cu = api.score(c, 'conf', 0, n)
        except Exception: break
        d = [a-b for a, b in zip(cu, pu)]
        m = sum(d)/len(d)
        var = sum((x-m)**2 for x in d)/max(1, len(d)-1)
        z = m/math.sqrt(var/len(d)+1e-12)
        if m > 0.01 and z >= 2.0 and z > best_z: best, best_z = c, z
    if best is not None: return {'submitted': True, 'successor': best, 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
