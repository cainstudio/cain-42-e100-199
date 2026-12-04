def research(g, api):
    parent = api.parent()
    diag = api.diagnose(parent, 'diag', g['diag_n']) if g['diag_n'] > 0 else None
    n_t = int(round(g['n_prop'] * g['frac_targeted'])) if diag else 0
    props = api.targeted(diag['id'])[:n_t] if n_t else []
    tries = 0
    while len(props) < g['n_prop'] and tries < 20 * g['n_prop']:
        tries += 1
        c = api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene'])
        if g['diversity'] and any(api.dist(c, q) < g['diversity'] for q in props):
            continue
        props.append(c)
    cands = props + ([parent] if g['preserve_parent'] else [])
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    pidx = len(cands) - 1 if g['preserve_parent'] else None
    keep = (g['keep1'], g['keep2'])
    parent_s1 = None
    for k, n in enumerate((g['s1'], g['s2'], g['s3'])):
        for i in alive:
            scores[i] += api.score(cands[i], 'main', len(scores[i]), n)
        means = {i: sum(scores[i]) / n for i in alive}
        if k == 0 and g['early_abort'] > 0:
            parent_s1 = parent_s1 if pidx is not None else sum(api.score(parent, 'main', 0, n)) / n
            ref = means[pidx] if pidx is not None else parent_s1
            if max(v for i, v in means.items() if i != pidx) < ref + g['early_abort']:
                return {'submitted': False, 'successor': None, 'outcome': 'EARLY_ABORT', 'n_candidates': len(props)}
        if k < 2:
            nk = 1 if k == 2 else max(1, int(round(len(alive) * keep[k])))
        else:
            nk = min(2, len(alive))
        alive = sorted(alive, key=lambda i: (-means[i], i))[:nk]
    finalists = [i for i in alive if i != pidx]
    if not finalists:
        return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': len(props)}
    pc = api.score(parent, 'conf', 0, g['conf_n'])
    best_gain, best = None, None
    for i in finalists:
        bc = api.score(cands[i], 'conf', 0, g['conf_n'])
        gain = (sum(bc) - sum(pc)) / g['conf_n']
        if best_gain is None or gain > best_gain:
            best_gain, best = gain, i
    sub = best_gain > g['accept_margin']
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
