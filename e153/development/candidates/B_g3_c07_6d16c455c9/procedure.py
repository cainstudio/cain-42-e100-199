def mech_build_candidates(api, parent):
    cands = [parent]
    try:
        d = api.diagnose(parent, 'main', 20)
        for c in list(api.targeted(d['id'], parent))[:6]:
            if all(api.dist(c, k) > 0.05 for k in cands):
                cands.append(c)
    except Exception:
        pass
    tries = 0
    while len(cands) < 16 and tries < 200:
        tries += 1
        c = api.jitter(parent, 0.2, True, 0.35)
        if all(api.dist(c, k) > 0.05 for k in cands):
            cands.append(c)
    while len(cands) < 16:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands

def research(g, api):
    parent = api.parent()
    try:
        cands = mech_build_candidates(api, parent)
    except Exception:
        cands = [parent]
    try:
        base = api.score(parent, 'main', 0, 20)
        base_m = sum(base) / len(base)
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exhausted_before_screen', 'n_candidates': len(cands)}
    best = None
    best_m = base_m
    for c in cands[1:]:
        try:
            u = api.score(c, 'main', 0, 20)
        except Exception:
            break
        m = sum(u) / len(u)
        if m > best_m + 0.01:
            best = c
            best_m = m
    if best is None:
        return {'submitted': False, 'successor': None, 'outcome': 'no_screen_improvement', 'n_candidates': len(cands)}
    try:
        cb = api.score(parent, 'conf', 0, 40)
        cc = api.score(best, 'conf', 0, 40)
        if sum(cc) / len(cc) > sum(cb) / len(cb) + 0.005:
            return {'submitted': True, 'successor': best, 'outcome': 'confirmed', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exhausted_before_confirm', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'not_confirmed', 'n_candidates': len(cands)}
