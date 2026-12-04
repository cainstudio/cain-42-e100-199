import math
import random
import statistics

def _lcb(xs, kappa):
    n = len(xs)
    if n == 0:
        return -1e9
    m = statistics.fmean(xs)
    sd = statistics.pstdev(xs) if n > 1 else 0.0
    return m - kappa * sd / math.sqrt(n)

def research(g, api):
    kappa = 0.5
    batch = 8
    rng = random.Random(12345)
    parent = api.parent()
    cands = [parent]
    try:
        dg = api.diagnose(parent, 'main', 20)
        for c in api.targeted(dg['id'], parent)[:6]:
            cands.append(c)
    except Exception:
        pass
    while len(cands) < 12:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    scores = [[] for _ in cands]
    alive = list(range(len(cands)))
    pos = 0
    try:
        while len(alive) > 1:
            if api.budget()['left'] < batch * len(alive) + 80:
                break
            got_any = False
            for i in alive:
                xs = api.score(cands[i], 'main', pos, pos + batch)
                if xs:
                    got_any = True
                scores[i] += list(xs)
            pos += batch
            if not got_any:
                break
            p_mean = statistics.fmean(scores[0]) if scores[0] else 0.0
            keep_alive = []
            for i in alive:
                if i != 0 and scores[i] and statistics.fmean(scores[i]) < p_mean - 0.1:
                    continue
                keep_alive.append(i)
            alive = keep_alive if keep_alive else alive
            ranked = sorted(alive, key=lambda i: (-_lcb(scores[i], kappa), i))
            k = max(1, int(math.ceil(len(ranked) * 0.5)))
            alive = ranked[:k]
        ranked = sorted(alive, key=lambda i: (-_lcb(scores[i], kappa), i))
        best = ranked[0]
        if best == 0:
            return {'submitted': False, 'successor': None, 'outcome': 'parent_best', 'n_candidates': len(cands)}
        nc = 40
        b_xs = api.score(cands[best], 'conf', 0, nc)
        p_xs = api.score(parent, 'conf', 0, nc)
        m = min(len(b_xs), len(p_xs))
        diffs = [b_xs[j] - p_xs[j] for j in range(m)]
        if m > 1 and statistics.fmean(diffs) > 0 and _lcb(diffs, kappa) > 0:
            return {'submitted': True, 'successor': cands[best], 'outcome': 'promoted', 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'not_confirmed', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
