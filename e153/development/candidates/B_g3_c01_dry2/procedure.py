import math
import statistics

def _mse(xs):
    n = len(xs)
    m = sum(xs) / n
    if n < 2:
        return m, float('inf')
    return m, statistics.stdev(xs) / math.sqrt(n)

def mech_halving_bracket(api, parent, n_init=8, batch=4, max_rounds=4):
    cands = [parent] + [api.jitter(parent, 0.1) for _ in range(n_init - 1)]
    scores = [[] for _ in cands]
    alive = list(range(len(cands)))
    cursor = 0
    stats = {}
    for _ in range(max_rounds):
        if len(alive) <= 2:
            break
        need = batch * len(alive)
        if api.budget()['left'] < need:
            break
        for i in alive:
            scores[i].extend(api.score(cands[i], 'main', cursor, cursor + batch))
        cursor += batch
        stats = {i: _mse(scores[i]) for i in alive}
        order = sorted(alive, key=lambda i: -stats[i][0])
        lead = order[0]
        ml, sl = stats[lead]
        keep = [i for i in order if stats[i][0] >= ml - (stats[i][1] + sl)]
        if len(keep) < 2:
            keep = order[:2]
        cap = max(2, len(alive) // 2)
        alive = keep[:cap]
    if not stats:
        return {'submitted': False, 'successor': None, 'outcome': 'no_round_completed', 'n_candidates': len(cands)}
    finals = sorted(alive, key=lambda i: -stats[i][0])[:2] if all(i in stats for i in alive) else alive[:2]
    conf_n = batch * 2
    if api.budget()['left'] < conf_n * (len(finals) + 1):
        return {'submitted': False, 'successor': None, 'outcome': 'budget_for_confirm', 'n_candidates': len(cands)}
    pm, pse = _mse(api.score(parent, 'conf', 0, conf_n))
    best = None
    for i in finals:
        m, se = _mse(api.score(cands[i], 'conf', 0, conf_n))
        if best is None or m > best[0]:
            best = (m, se, i)
    bm, bse, bi = best
    if bm - pm > bse + pse:
        return {'submitted': True, 'successor': cands[bi], 'outcome': 'promoted', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_significant_gain', 'n_candidates': len(cands)}

def research(g, api):
    try:
        return mech_halving_bracket(api, api.parent())
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'aborted', 'n_candidates': 0}
