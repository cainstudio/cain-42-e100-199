import math
import statistics

def research(g, api):
    parent = api.parent()
    sigma = g.get('sigma', 0.2)
    n_props = g.get('n_props', 24)
    min_dist = g.get('min_dist', 0.05)
    screen_n = g.get('screen_n', 16)
    conf_n = g.get('conf_n', 32)
    keep = g.get('keep', 4)
    margin = g.get('margin', 0.0)
    cands = []
    try:
        diag = api.diagnose(parent, 'main', g.get('diag_n', 12))
        for c in api.targeted(diag['id'], parent):
            cands.append(c)
        for i in range(n_props):
            s = sigma if i % 2 == 0 else sigma / 2.0
            cands.append(api.jitter(parent, s))
        kept = []
        for c in cands:
            if all(api.dist(c, k) >= min_dist for k in kept):
                kept.append(c)
        scored = []
        for c in kept:
            if api.budget()['left'] < screen_n:
                break
            s = api.score(c, 'main', 0, screen_n)
            scored.append((statistics.mean(s), c))
        scored.sort(key=lambda t: -t[0])
        top = [c for _, c in scored[:keep]]
        if not top or api.budget()['left'] < conf_n:
            return {'submitted': False, 'successor': None, 'outcome': 'no_confirmation_budget', 'n_candidates': len(kept)}
        pm = statistics.mean(api.score(parent, 'conf', 0, conf_n))
        best = None
        best_gain = -math.inf
        for c in top:
            if api.budget()['left'] < conf_n:
                break
            cm = statistics.mean(api.score(c, 'conf', 0, conf_n))
            if cm - pm > best_gain:
                best_gain = cm - pm
                best = c
        if best is not None and best_gain > margin:
            return {'submitted': True, 'successor': best, 'outcome': 'promoted gain=%.4f' % best_gain, 'n_candidates': len(kept)}
        return {'submitted': False, 'successor': None, 'outcome': 'no_significant_gain', 'n_candidates': len(kept)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'stopped: exception', 'n_candidates': len(cands)}
