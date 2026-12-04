import statistics, math
def research(g, api):
    gg = {'accept_margin': 0.0, 'z_conf': 1.0, 'n_diag': 20, 'n_screen': 30, 'n_cands': 8}
    if isinstance(g, dict):
        for k in gg:
            if k in g:
                gg[k] = g[k]
    parent = api.parent()
    cands = []
    try:
        if api.budget()['left'] > gg['n_diag'] + 50:
            d = api.diagnose(parent, 'main', gg['n_diag'])
            try:
                cands = list(api.targeted(d['id'], parent))
            except Exception:
                cands = []
        while len(cands) < gg['n_cands']:
            cands.append(api.jitter(parent, 0.2))
        n = gg['n_screen']
        if api.budget()['left'] < 2 * n + 20:
            return {'submitted': False, 'successor': None, 'outcome': 'BUDGET', 'n_candidates': len(cands)}
        pm = statistics.mean(api.score(parent, 'main', 0, n))
        best, best_m = None, pm
        for c in cands:
            if api.budget()['left'] < n + 20:
                break
            m = statistics.mean(api.score(c, 'main', 0, n))
            if m > best_m:
                best, best_m = c, m
        if best is None:
            return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATE', 'n_candidates': len(cands)}
        n_conf = max(2, min(40, api.budget()['left'] // 2))
        pc = api.score(parent, 'conf', 0, n_conf)
        bc = api.score(best, 'conf', 0, n_conf)
        diffs = [b - p for b, p in zip(bc, pc)]
        gain = statistics.mean(diffs)
        sem = statistics.stdev(diffs) / math.sqrt(len(diffs)) if len(diffs) > 1 else float('inf')
        sub = gain > gg['accept_margin'] and gain - gg['z_conf'] * sem > 0
        if sub:
            return {'submitted': True, 'successor': best, 'outcome': 'SUBMITTED', 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_REJECTED', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET', 'n_candidates': len(cands)}
