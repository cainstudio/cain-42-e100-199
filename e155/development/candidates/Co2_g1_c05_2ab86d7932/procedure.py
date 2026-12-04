import math, statistics
def research(g, api):
    parent = api.parent()
    cands = [parent] + [api.jitter(parent, 0.2) for _ in range(8)]
    scores = {i: [] for i in range(len(cands))}
    alive = list(range(len(cands)))
    start, batch = 0, 10
    def key(i):
        s = scores[i]
        n = len(s)
        m = sum(s) / n
        sd = statistics.stdev(s) if n > 1 else 0.0
        return (-(m - 0.5 * sd / math.sqrt(n)), i)
    while len(alive) > 2 and batch * len(alive) <= api.budget()['left']:
        for i in alive:
            scores[i] += api.score(cands[i], 'main', start, start + batch)
        start += batch
        batch *= 2
        alive = sorted(alive, key=key)[:max(2, len(alive) // 2)]
    best = alive[0]
    k = 30
    if api.budget()['left'] < 2 * k:
        return {'submitted': False, 'successor': None, 'outcome': 'no_confirm_budget', 'n_candidates': len(cands)}
    pc = api.score(parent, 'conf', 0, k)
    bc = api.score(cands[best], 'conf', 0, k)
    diff = sum(b - p for b, p in zip(bc, pc)) / k
    ok = best != 0 and diff > 0.01
    return {'submitted': ok, 'successor': cands[best] if ok else None, 'outcome': 'promoted' if ok else 'kept_parent', 'n_candidates': len(cands)}
