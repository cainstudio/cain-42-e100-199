def research(g, api):
    parent = api.parent()
    left = api.budget()['left']
    n_prop = 8
    sigma = 0.3
    p_gene = 0.35
    targeted = []
    try:
        d = api.diagnose(parent, 'diag', 10)
        targeted = list(api.targeted(d['id'], parent))
    except Exception:
        targeted = []
    n_t = min(len(targeted), n_prop // 2)
    pool = [api.jitter(parent, sigma, genes=True, p_gene=p_gene) for _ in range(3 * n_prop)]
    props = list(targeted[:n_t])
    while len(props) < n_prop and pool:
        if props:
            i = max(range(len(pool)), key=lambda j: min(api.dist(pool[j], q) for q in props))
        else:
            i = 0
        props.append(pool.pop(i))
    cands = [parent] + props
    try:
        k = max(1, api.budget()['left'] // (2 * len(cands) + 4))
        scores = {}
        for idx, c in enumerate(cands):
            u = api.score(c, 'diag', 0, k)
            scores[idx] = sum(u) / len(u)
        best = max(scores, key=lambda i: scores[i])
        if best == 0:
            return {'submitted': False, 'successor': None, 'outcome': 'parent_best', 'n_candidates': len(cands)}
        kc = max(1, min(k, api.budget()['left'] // 2))
        pc = api.score(parent, 'conf', 0, kc)
        cc = api.score(cands[best], 'conf', 0, kc)
        if sum(cc) > sum(pc):
            return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'not_confirmed', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exceeded', 'n_candidates': len(cands)}
