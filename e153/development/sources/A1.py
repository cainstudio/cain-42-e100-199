def mech_targeted_seed(api, parent):
    """Seed candidates from human-designed repair rules for the parent's failure profile on 20 main tasks; diagnose or targeted failures are swallowed."""
    out = []
    try:
        d = api.diagnose(parent, 'main', 20)
        out.extend(api.targeted(d['id'], parent))
    except Exception:
        pass
    return out


def mech_diverse_jitter(api, parent, n_prop, sigma):
    """Build n_prop candidates: a pool of jitters at sigma/2 and sigma, first item taken, then greedy max-min-distance (farthest-point) selection."""
    k = max(1, (3 * n_prop) // 2)
    pool = [api.jitter(parent, sigma / 2) for _ in range(k)] + [api.jitter(parent, sigma) for _ in range(k)]
    chosen = []
    if pool:
        chosen.append(pool.pop(0))
    while pool and len(chosen) < n_prop:
        best_i = max(range(len(pool)), key=lambda i: min(api.dist(pool[i], c) for c in chosen))
        chosen.append(pool.pop(best_i))
    return chosen


def mech_halving(api, cands):
    """Successive halving on main tasks: score alive candidates on doubling blocks (16,32,...) while budget allows, keep top half by mean; return index of best."""
    alive = list(range(len(cands)))
    hist = {i: [] for i in alive}
    t0, width = 0, 16
    while len(alive) > 1 and api.budget()['left'] > 2 * width * len(alive):
        for i in alive:
            hist[i].extend(api.score(cands[i], 'main', t0, t0 + width))
        t0 += width
        width *= 2
        ranked = sorted(alive, key=lambda i: -(sum(hist[i]) / max(1, len(hist[i]))))
        alive = ranked[:max(1, len(ranked) // 2)]
    return alive[0]


def mech_paired_z(a, b):
    """Mean paired difference (b minus a) and its t-like z statistic over the common prefix length."""
    import math
    n = min(len(a), len(b))
    if n < 2:
        return -1e9, 0.0
    diffs = [b[i] - a[i] for i in range(n)]
    m = sum(diffs) / n
    var = sum((x - m) ** 2 for x in diffs) / (n - 1)
    se = math.sqrt(var / n) if var > 0 else 1e-9
    return m, m / se


def mech_confirm(api, parent, w, n_cands):
    """Confirm on conf pool: 32 tasks, extended to 64 if z<1 and m>0; accept if m>0.01 and z>=1.645."""
    try:
        pa = api.score(parent, 'conf', 0, 32)
        pc = api.score(w, 'conf', 0, 32)
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget exhausted before confirmation', 'n_candidates': n_cands}
    m, z = mech_paired_z(pa, pc)
    if z < 1.0 and m > 0:
        try:
            pa2 = api.score(parent, 'conf', 32, 64)
            pc2 = api.score(w, 'conf', 32, 64)
            pa = pa + pa2
            pc = pc + pc2
            m, z = mech_paired_z(pa, pc)
        except Exception:
            pass
    if m > 0.01 and z >= 1.645:
        return {'submitted': True, 'successor': w, 'outcome': 'confirmed', 'n_candidates': n_cands}
    return {'submitted': False, 'successor': None, 'outcome': 'not confirmed', 'n_candidates': n_cands}


def research(g, api):
    import random, math
    parent = api.parent()
    n_prop = 8
    sigma = 0.3
    cands = mech_targeted_seed(api, parent)
    cands.extend(mech_diverse_jitter(api, parent, n_prop, sigma))
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'no candidates', 'n_candidates': 0}
    w = cands[mech_halving(api, cands)]
    return mech_confirm(api, parent, w, len(cands))
