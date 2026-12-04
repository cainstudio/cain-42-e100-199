import math, random, statistics

def research(api, g=None):
    g = g or {}
    accept_margin = g.get('accept_margin', 0.0)
    z = g.get('conf_z', 1.0)
    conf_n = g.get('conf_n', 20)
    screen_n = g.get('screen_n', 20)
    k = g.get('k', 6)
    try:
        parent = api.parent()
        cands = [parent] + [api.jitter(parent, 0.1) for _ in range(k)]
        scored = []
        for c in cands:
            s = api.score(c, 'main', 0, screen_n)
            scored.append((sum(s) / len(s), c))
        best = max(scored, key=lambda t: t[0])[1]
        if best is parent:
            return {'submitted': False, 'successor': None, 'outcome': 'no_improvement', 'n_candidates': len(cands)}
        bc = api.score(best, 'conf', 0, conf_n)
        pc = api.score(parent, 'conf', 0, conf_n)
        d = [bc[i] - pc[i] for i in range(conf_n)]
        gain = statistics.mean(d)
        se = statistics.stdev(d) / math.sqrt(conf_n) if conf_n >= 2 else 0.0
        sub = gain > accept_margin and gain - z * se > 0
        return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': 0}
