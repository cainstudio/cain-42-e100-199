import math
import statistics

def mech_no_budget(n):
    '''Return the no_budget outcome record for n candidates.'''
    return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': n}

def mech_build_candidates(api, parent, diag_id, n_cand):
    '''Targeted repairs for the diagnosed failure, padded with sigma 0.2 jitter, truncated to n_cand.'''
    cands = list(api.targeted(diag_id, parent))
    while len(cands) < n_cand:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    return cands[:n_cand]

def mech_halving_screen(api, cands, stage_ns, conf_n, keep_frac):
    '''Successive halving on main tasks: each stage scores survivors on fresh tasks, keeps the top fraction by cumulative mean; stops early if budget cannot cover the next stage plus confirmation.'''
    alive = [[c, [], 0] for c in cands]
    start = 0
    for stage, n_tasks in enumerate(stage_ns):
        if api.budget()['left'] < n_tasks * len(alive) + 2 * conf_n:
            break
        for entry in alive:
            u = api.score(entry[0], 'main', start, start + n_tasks)
            entry[1].extend(u)
        start += n_tasks
        alive.sort(key=lambda e: -(sum(e[1]) / len(e[1])))
        k = max(1, int(math.ceil(len(alive) * keep_frac)))
        alive = alive[:k]
        if len(alive) == 1:
            break
    scored = [(sum(e[1]) / len(e[1]), e[0]) for e in alive if e[1]]
    scored.sort(key=lambda t: -t[0])
    return scored

def mech_paired_confirm(api, parent, best, cn, accept_margin, conf_z):
    '''Paired confirmation: accept only if mean gain exceeds accept_margin plus conf_z times the standard error of the paired differences.'''
    pc = api.score(parent, 'conf', 0, cn)
    bc = api.score(best, 'conf', 0, cn)
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / cn
    se = statistics.pstdev(diffs) / math.sqrt(cn) if cn > 1 else 0.0
    if se <= 0:
        se = 1e-9
    return gain > accept_margin + conf_z * se

def research(g, api):
    defaults = {'accept_margin': 0.0, 'conf_z': 1.0, 'stage_ns': [10, 20, 30], 'keep_frac': 0.5, 'conf_n': 40, 'n_cand': 12, 'diag_n': 20}
    gg = dict(defaults)
    if g:
        gg.update(g)
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + 2 * g['conf_n']:
        return mech_no_budget(0)
    d = api.diagnose(parent, 'diag', g['diag_n'])
    cands = mech_build_candidates(api, parent, d['id'], g['n_cand'])
    scored = mech_halving_screen(api, cands, g['stage_ns'], g['conf_n'], g['keep_frac'])
    if not scored:
        return mech_no_budget(len(cands))
    best = scored[0][1]
    cn = g['conf_n']
    if api.budget()['left'] < 2 * cn:
        return mech_no_budget(len(cands))
    sub = mech_paired_confirm(api, parent, best, cn, g['accept_margin'], g.get('conf_z', 1.0))
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
