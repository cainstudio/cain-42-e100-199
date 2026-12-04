import math, statistics
def _mean(x):
    return sum(x)/len(x) if x else float('-inf')
def _shrunk(x):
    if len(x) < 2:
        return _mean(x)
    return _mean(x) - 0.5*statistics.stdev(x)/math.sqrt(len(x))
def research(g, api=None):
    if api is None:
        api = g
    parent = api.parent()
    n_cand = 12
    chunk = 8
    cands = [api.jitter(parent, 0.2, True, 0.35) for _ in range(n_cand)]
    scores = [[] for _ in cands]
    pl = []
    alive = list(range(n_cand))
    stage = 0
    while stage < 6:
        need = (len(alive)+1)*chunk
        if api.budget()['left'] < need + 40:
            break
        s, e = stage*chunk, (stage+1)*chunk
        pl += api.score(parent, 'main', s, e)
        for i in alive:
            scores[i] += api.score(cands[i], 'main', s, e)
        pm = _mean(pl)
        keep = [i for i in alive if _mean(scores[i]) >= pm - 0.05]
        if keep:
            alive = keep
        alive = sorted(alive, key=lambda i: (-_shrunk(scores[i]), i))[:max(2, len(alive)//2)]
        stage += 1
    if stage == 0 or not alive:
        return {'submitted': False, 'successor': None, 'outcome': 'no_stage', 'n_candidates': n_cand}
    best = alive[0]
    try:
        if api.budget()['left'] < 48:
            return {'submitted': False, 'successor': None, 'outcome': 'budget_low', 'n_candidates': n_cand}
        pc = api.score(parent, 'conf', 0, 24)
        cc = api.score(cands[best], 'conf', 0, 24)
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exceeded', 'n_candidates': n_cand}
    if _mean(cc) > _mean(pc):
        return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': n_cand}
    return {'submitted': False, 'successor': None, 'outcome': 'not_better', 'n_candidates': n_cand}