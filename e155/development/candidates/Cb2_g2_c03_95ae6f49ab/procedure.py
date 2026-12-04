import math
import statistics

def research(g, api):
    parent = api.parent()
    margin = 0.01
    cands = []
    try:
        d = api.diagnose(parent, 'diag', 20)
        cands = list(api.targeted(d['id'], parent))
    except Exception:
        cands = []
    for _ in range(12):
        try:
            cands.append(api.jitter(parent, 0.1))
        except Exception:
            break
    scored = []
    for c in cands:
        try:
            u = api.score(c, 'main', 0, 30)
            scored.append((statistics.mean(u), c))
        except Exception:
            break
    scored.sort(key=lambda t: -t[0])
    for _, c in scored[:2]:
        try:
            pc = api.score(parent, 'conf', 0, 40)
            cc = api.score(c, 'conf', 0, 40)
        except Exception:
            return {'submitted': False, 'successor': None, 'outcome': 'budget_exhausted', 'n_candidates': len(cands)}
        g_ = [b_ - a_ for a_, b_ in zip(pc, cc)]
        h = len(g_) // 2
        if h == 0:
            continue
        if statistics.mean(g_) > margin and statistics.mean(g_[:h]) > 0 and statistics.mean(g_[h:]) > 0:
            return {'submitted': True, 'successor': c, 'outcome': 'accepted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_consistent_gain', 'n_candidates': len(cands)}
