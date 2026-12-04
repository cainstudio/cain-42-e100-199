import math
import statistics

def research(g, api):
    conf_n = g.get('conf_n', 40)
    screen_n = g.get('screen_n', 60)
    n_cand = g.get('n_cand', 8)
    sigma = g.get('sigma', 0.2)
    lcb_z = g.get('lcb_z', 1.0)
    accept_margin = g.get('accept_margin', 0.0)
    parent = api.parent()
    need = n_cand * screen_n + 2 * conf_n
    if api.budget()['left'] < need:
        return {'submitted': False, 'successor': None, 'outcome': 'insufficient budget for full run', 'n_candidates': 0}
    cands = [api.jitter(parent, sigma) for _ in range(n_cand)]
    scores = [statistics.mean(api.score(c, 'main', 0, screen_n)) for c in cands]
    best = max(range(len(cands)), key=lambda i: scores[i])
    pc = api.score(parent, 'conf', 0, conf_n)
    bc = api.score(cands[best], 'conf', 0, conf_n)
    d = [b - p for b, p in zip(bc, pc)]
    n = len(d)
    gain = sum(d) / n
    sd = statistics.stdev(d) if n > 1 else 0.0
    lcb = gain - lcb_z * sd / math.sqrt(n)
    sub = lcb > accept_margin
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'lcb=%.4f gain=%.4f' % (lcb, gain), 'n_candidates': len(cands)}
