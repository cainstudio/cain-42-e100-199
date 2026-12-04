def mech_farthest_pool(g, api, parent, props):
    over = max(1, int(g.get('oversample', 3)))
    need_total = max(0, g['n_prop'] - len(props))
    pool = []
    tries = 0
    while len(pool) < over * max(1, need_total) and tries < 20 * max(1, g['n_prop']) * over:
        tries += 1
        pool.append(api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene']))
    chosen = list(props)
    need = g['n_prop'] - len(chosen)
    while need > 0 and pool:
        if chosen:
            best_j = max(range(len(pool)), key=lambda j: min(api.dist(pool[j], q) for q in chosen + [parent]))
        else:
            best_j = max(range(len(pool)), key=lambda j: api.dist(pool[j], parent))
        chosen.append(pool.pop(best_j))
        need -= 1
    return chosen


def paired_margin_lcb(diffs, z):
    n = len(diffs)
    if n < 2:
        return -float('inf')
    m = sum(diffs) / n
    var = sum((d - m) ** 2 for d in diffs) / (n - 1)
    return m - z * math.sqrt(var / n)


def research(g, api):
    try:
        parent = api.parent()
        diag = None
        if g['diag_n'] > 0:
            diag = api.diagnose(parent, 'diag', g['diag_n'])
        n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
        props = list(api.targeted(diag['id']))[:n_t] if (n_t and diag) else []
        props = mech_farthest_pool(g, api, parent, props)
        include_parent = bool(g['preserve_parent']) or not props
        cands = props + ([parent] if include_parent else [])
        if not cands:
            return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
        pidx = len(cands) - 1 if include_parent else None
        alive = list(range(len(cands)))
        scores = {i: [] for i in alive}
        stages = (g['s1'], g['s2'], g['s3'])
        keep = (g['keep1'], g['keep2'], 0.0)
        for k, n in enumerate(stages):
            n = max(1, int(n))
            if not alive:
                break
            for i in alive:
                scores[i] += api.score(cands[i], 'main', len(scores[i]), len(scores[i]) + n)
            means = {i: (sum(scores[i]) / len(scores[i]) if scores[i] else -float('inf')) for i in alive}
            if k == 0 and g['early_abort'] > 0:
                if pidx is not None:
                    ref = means[pidx]
                else:
                    ref = sum(api.score(parent, 'main', 0, n)) / n
                others = [v for i, v in means.items() if i != pidx]
                if others and max(others) < ref + g['early_abort']:
                    return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
            nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
            alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
        if not alive:
            return {'submitted': False, 'successor': None, 'outcome': 'NO_SURVIVOR', 'n_candidates': len(props)}
        best = alive[0]
        if pidx is not None and best == pidx:
            return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
        cn = max(1, int(g['conf_n']))
        pc = api.score(parent, 'conf', 0, cn)
        bc = api.score(cands[best], 'conf', 0, cn)
        L = min(len(pc), len(bc))
        if L < 2:
            return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
        diffs = [bc[t] - pc[t] for t in range(L)]
        gain = sum(diffs) / L
        lcb = paired_margin_lcb(diffs, g.get('lcb_z', 1.0))
        sub = gain > g['accept_margin'] and lcb > 0.0
        return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_OR_ERROR_ABORT', 'n_candidates': 0}
