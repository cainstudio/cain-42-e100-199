def research(g, api):
    parent = api.parent()
    sigma, p_gene, n_prop, n_scr = 0.2, 0.35, 6, 16
    pool = [api.jitter(parent, sigma, genes=True, p_gene=p_gene) for _ in range(3*n_prop)]
    chosen = []
    while pool and len(chosen) < n_prop:
        bi, bd = 0, -1.0
        for i, c in enumerate(pool):
            d = min([api.dist(c, parent)] + [api.dist(c, s) for s in chosen])
            if d > bd:
                bi, bd = i, d
        chosen.append(pool.pop(bi))
    try:
        base = api.score(parent, 'diag', 0, n_scr)
        base_m = sum(base)/len(base)
        scored = []
        for c in chosen:
            u = api.score(c, 'diag', 0, n_scr)
            scored.append((sum(u)/len(u), c))
        scored.sort(key=lambda t: -t[0])
        top = scored[:max(1, n_prop//2)]
        best_cfg, best_m = None, base_m
        for m, c in top:
            if m > best_m:
                best_cfg, best_m = c, m
        if best_cfg is None:
            return {'submitted': False, 'successor': None, 'outcome': 'no_improvement', 'n_candidates': len(chosen)}
        conf = api.score(best_cfg, 'conf', 0, 2*n_scr)
        cf = api.score(parent, 'conf', 0, 2*n_scr)
        if sum(conf) > sum(cf):
            return {'submitted': True, 'successor': best_cfg, 'outcome': 'promoted', 'n_candidates': len(chosen)}
        return {'submitted': False, 'successor': None, 'outcome': 'conf_gate_failed', 'n_candidates': len(chosen)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(chosen)}
