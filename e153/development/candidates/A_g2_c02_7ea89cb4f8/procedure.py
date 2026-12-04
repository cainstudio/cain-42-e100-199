def research(g, api):
    parent = api.parent()
    n = 20
    reps = []
    try:
        d = api.diagnose(parent, 'main', n)
        reps = list(api.targeted(d['id'], parent))[:3]
    except Exception:
        reps = []
    cands = [parent] + [api.jitter(parent, 0.2) for _ in range(6)] + reps
    scored = []
    try:
        for c in cands:
            if api.budget()['left'] < n:
                break
            u = api.score(c, 'main', 0, n)
            scored.append((sum(u) / len(u), c))
    except Exception:
        pass
    if not scored:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    scored.sort(key=lambda t: t[0], reverse=True)
    top = [c for _, c in scored[:2] if c is not parent]
    try:
        pu = api.score(parent, 'conf', 0, n)
        pmean = sum(pu) / len(pu)
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    for c in top:
        if api.budget()['left'] < n:
            break
        try:
            cu = api.score(c, 'conf', 0, n)
        except Exception:
            break
        cmean = sum(cu) / len(cu)
        if cmean > pmean:
            return {'submitted': True, 'successor': c, 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
