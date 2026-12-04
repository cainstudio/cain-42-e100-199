def mech_halving_vs_parent(api, parent, cands):
    alive = list(range(len(cands)))
    hist = {i: [] for i in alive}
    t0, width = 0, 16
    while len(alive) > 1 and api.budget()['left'] > 2 * width * (len(alive) + 1):
        ph = api.score(parent, 'main', t0, t0 + width)
        for i in alive:
            hist[i].extend(api.score(cands[i], 'main', t0, t0 + width))
            hist.setdefault('p', [])
        hist.setdefault('p', []).extend(ph)
        t0 += width
        width *= 2
        ranked = sorted(alive, key=lambda i: -(sum(hist[i]) / max(1, len(hist[i]))))
        alive = ranked[:max(1, len(ranked) // 2)]
    return alive[0]


def research(g, api):
    import random, math
    parent = api.parent()
    n_prop = 8
    sigma = 0.3
    cands = mech_targeted_seed(api, parent)
    cands.extend(mech_diverse_jitter(api, parent, n_prop, sigma))
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'no candidates', 'n_candidates': 0}
    w = cands[mech_halving_vs_parent(api, parent, cands)]
    return mech_confirm(api, parent, w, len(cands))
