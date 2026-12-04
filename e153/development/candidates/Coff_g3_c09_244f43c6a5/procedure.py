import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_diverse_candidates(api, parent, diag_id, n_cand, min_dist, sigma):
    out = []
    for c in api.targeted(diag_id, parent):
        if len(out) >= n_cand:
            break
        if all(api.dist(c, o) >= min_dist for o in out):
            out.append(c)
    tries = 0
    while len(out) < n_cand and tries < 20 * n_cand:
        tries += 1
        c = api.jitter(parent, sigma, True, 0.35)
        if all(api.dist(c, o) >= min_dist for o in out):
            out.append(c)
    while len(out) < n_cand:
        out.append(api.jitter(parent, sigma, True, 0.35))
    return out

def mech_halving_screen(api, cands, screen_n, conf_n):
    stats = [[] for _ in cands]
    alive = list(range(len(cands)))
    pos = 0
    while alive:
        cost = len(alive) * screen_n
        if api.budget()['left'] < cost + 2 * conf_n:
            break
        for i in alive:
            stats[i].extend(api.score(cands[i], 'main', pos, pos + screen_n))
        pos += screen_n
        alive.sort(key=lambda i: -sum(stats[i]) / len(stats[i]))
        if len(alive) == 1:
            break
        alive = alive[:(len(alive) + 1) // 2]
    return [(sum(stats[i]) / len(stats[i]), cands[i]) for i in range(len(cands)) if stats[i]]

def mech_paired_confirm(api, parent, best, cn, accept_margin, conf_z):
    pc = api.score(parent, 'conf', 0, cn)
    bc = api.score(best, 'conf', 0, cn)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / cn
    se = statistics.pstdev(diffs) / math.sqrt(cn) if cn > 1 else 0.0
    if se <= 0:
        se = 1e-9
    return gain > accept_margin + conf_z * se

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20, 'min_dist': 0.5, 'sigma': 0.2}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_diverse_candidates(api, parent, d['id'], g['n_cand'], g['min_dist'], g['sigma'])
    scored = mech_halving_screen(api, cands, g['screen_n'], g['conf_n'])
    if not scored:
        return mech_no_budget(len(cands))
    scored.sort(key=lambda t: -t[0])
    best = scored[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
