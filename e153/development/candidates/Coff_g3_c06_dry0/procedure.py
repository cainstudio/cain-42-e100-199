import math
import statistics

def mech_no_budget(n):
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_halve(api, cands, n0, rounds, keep, reserve):
    lists = {i: [] for i in range(len(cands))}
    alive = list(range(len(cands)))
    done = 0
    size = n0
    for r in range(rounds):
        for i in alive:
            if api.budget()['left'] < reserve + size:
                return alive, lists
            lists[i].extend(api.score(cands[i], 'main', done, done + size))
        done += size
        size *= 2
        alive = sorted(alive, key=lambda i: (sum(lists[i]) / len(lists[i]) if lists[i] else -1e9), reverse=True)
        alive = alive[:max(1, int(math.ceil(len(alive) * keep)))]
    return alive, lists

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
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'screen_n': 20, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20, 'rounds': 2, 'keep': 0.25}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    cn = g['conf_n']
    if api.budget()['left'] < g['diag_n'] + 2 * cn:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    alive, lists = mech_halve(api, cands, g['screen_n'], g['rounds'], g['keep'], 2 * cn)
    if not alive or not lists[alive[0]]:
        return mech_no_budget(len(cands))
    best = cands[alive[0]]
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g['conf_z'])
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
