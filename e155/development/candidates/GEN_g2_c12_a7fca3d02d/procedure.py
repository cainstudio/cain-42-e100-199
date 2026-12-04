import random
def research(g, api):
    rng = random.Random(0)
    parent = api.parent()
    try:
        cands = [api.jitter(parent, 0.2) for _ in range(6)]
        pu = api.score(parent, 'main', 0, 10)
        pmean = sum(pu) / max(1, len(pu))
        best, best_m = None, pmean
        for c in cands:
            u = api.score(c, 'main', 0, 10)
            m = sum(u) / max(1, len(u))
            if m > best_m:
                best, best_m = c, m
        if best is None:
            return {'submitted': False, 'successor': None, 'outcome': 'no_improvement', 'n_candidates': len(cands)}
        cu = api.score(best, 'conf', 0, 20)
        pc = api.score(parent, 'conf', 0, 20)
        if sum(cu) > sum(pc):
            return {'submitted': True, 'successor': best, 'outcome': 'confirmed', 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'not_confirmed', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exceeded', 'n_candidates': 0}
