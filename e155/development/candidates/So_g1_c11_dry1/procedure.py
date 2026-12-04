def research(g, api):
    parent = api.parent()
    n_props = int(g.get('n_props', 12))
    stages = list(g.get('stages', [8, 24]))
    conf_n = int(g.get('conf_n', 32))
    margin = float(g.get('accept_margin', 0.0))
    sigma = float(g.get('sigma', 0.2))
    gate = float(g.get('screen_gate', 0.0))
    try:
        props = [api.jitter(parent, sigma) for _ in range(n_props)]
        cands = [parent] + props
        sums = [0.0] * len(cands)
        counts = [0] * len(cands)
        alive = list(range(len(cands)))
        means = {}
        for s in stages:
            for i in alive:
                need = s - counts[i]
                if need > 0:
                    sums[i] += sum(api.score(cands[i], 'main', counts[i], counts[i] + need))
                    counts[i] += need
            means = {i: sums[i] / counts[i] for i in alive}
            alive = sorted(alive, key=lambda i: -means[i])[:max(2, len(alive) // 2)]
        best = alive[0]
        if best == 0:
            return {'submitted': False, 'successor': None, 'outcome': 'PARENT_WON_SCREEN', 'n_candidates': n_props}
        pmean = sums[0] / counts[0]
        if gate > 0 and means[best] < pmean + gate * margin:
            return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_SKIPPED', 'n_candidates': n_props}
        pc = api.score(parent, 'conf', 0, conf_n)
        bc = api.score(cands[best], 'conf', 0, conf_n)
        gain = (sum(bc) - sum(pc)) / conf_n
        sub = gain > margin
        return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': n_props}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_EXHAUSTED', 'n_candidates': n_props}
