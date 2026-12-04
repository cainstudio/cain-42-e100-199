import math
import statistics

def elim_radius(a, b, z=1.0):
    va = statistics.pvariance(a) if len(a) > 1 else 0.0
    vb = statistics.pvariance(b) if len(b) > 1 else 0.0
    return z * math.sqrt(va / len(a) + vb / len(b))

def research(g, api):
    parent = api.parent()
    cands = [parent] + [api.jitter(parent, 0.3) for _ in range(8)]
    alive = list(range(len(cands)))
    scores = {i: [] for i in alive}
    means = {}
    done = 0
    try:
        for end in [8, 16, 32]:
            for i in alive:
                scores[i].extend(api.score(cands[i], 'main', done, end))
            done = end
            means = {i: statistics.mean(scores[i]) for i in alive}
            L = max(alive, key=lambda i: means[i])
            alive = [i for i in alive if i == L or i == 0 or means[i] >= means[L] - elim_radius(scores[i], scores[L])]
            if len(alive) <= 2:
                break
        fin = sorted(alive, key=lambda i: means[i], reverse=True)[:2]
        if not fin or fin[0] == 0:
            return {'submitted': False, 'successor': None, 'outcome': 'no_improvement', 'n_candidates': len(cands)}
        best = fin[0]
        cb = api.score(cands[best], 'conf', 0, 16)
        cp = api.score(parent, 'conf', 0, 16)
        if statistics.mean(cb) - statistics.mean(cp) > elim_radius(cb, cp, z=1.0):
            return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'not_confirmed', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exhausted', 'n_candidates': len(cands)}
