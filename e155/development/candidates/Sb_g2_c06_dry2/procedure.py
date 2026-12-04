import math
import statistics

def paired_lcb(diffs, z=1.645):
    n = len(diffs)
    if n < 2:
        return -1e9
    m = statistics.fmean(diffs)
    s = statistics.stdev(diffs)
    return m - z * s / math.sqrt(n)

def research(g, api):
    parent = api.parent()
    cands = []
    try:
        d = api.diagnose(parent, 'main', 20)
        cands = list(api.targeted(d['id'], parent))[:4]
    except Exception:
        cands = []
    if not cands:
        cands = [api.jitter(parent, 0.1) for _ in range(3)]
    n_cand = len(cands)
    try:
        pu = api.score(parent, 'main', 0, 20)
        best, best_gain = None, 0.0
        for c in cands:
            cu = api.score(c, 'main', 0, 20)
            gain = statistics.fmean([a - b for a, b in zip(cu, pu)])
            if gain > best_gain:
                best, best_gain = c, gain
        if best is None:
            return {'submitted': False, 'successor': None, 'outcome': 'no_screen_gain', 'n_candidates': n_cand}
        pc = api.score(parent, 'conf', 0, 40)
        cc = api.score(best, 'conf', 0, 40)
        if paired_lcb([a - b for a, b in zip(cc, pc)]) > 0:
            return {'submitted': True, 'successor': best, 'outcome': 'lcb_accept', 'n_candidates': n_cand}
        return {'submitted': False, 'successor': None, 'outcome': 'lcb_reject', 'n_candidates': n_cand}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': n_cand}
