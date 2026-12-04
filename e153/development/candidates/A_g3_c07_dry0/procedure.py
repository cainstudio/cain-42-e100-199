def research(g, api):
    import random
    import math
    parent = api.parent()
    cands = []
    try:
        d = api.diagnose(parent, 'main', 8)
        cands.extend(api.targeted(d['id'], parent) or [])
    except Exception:
        pass
    for _ in range(6):
        try:
            cands.append(api.jitter(parent, 0.3, True, 0.35))
        except Exception:
            pass
    if not cands:
        return {'submitted': False, 'successor': None, 'outcome': 'no candidates', 'n_candidates': 0}
    try:
        alive = list(range(len(cands)))
        diffs = {i: [] for i in alive}
        t0, width = 0, 8
        while len(alive) > 1 and api.budget()['left'] > width * (len(alive) + 1) + 16:
            ph = api.score(parent, 'main', t0, t0 + width)
            for i in alive:
                s = api.score(cands[i], 'main', t0, t0 + width)
                diffs[i].extend(a - b for a, b in zip(s, ph))
            t0 += width
            width = min(width * 2, 64)
            ranked = sorted(alive, key=lambda i: -(sum(diffs[i]) / max(1, len(diffs[i]))))
            alive = ranked[:max(1, len(ranked) // 2)]
        w = alive[0]
        left = api.budget()['left']
        n = min(64, left // 2 - 1)
        if n < 8:
            return {'submitted': False, 'successor': None, 'outcome': 'insufficient budget to confirm', 'n_candidates': len(cands)}
        cp = api.score(parent, 'conf', 0, n)
        cc = api.score(cands[w], 'conf', 0, n)
        m = min(len(cp), len(cc))
        d_conf = [cc[k] - cp[k] for k in range(m)]
        gain = sum(d_conf) / max(1, m)
        var = sum((x - gain) ** 2 for x in d_conf) / max(1, m - 1)
        se = math.sqrt(var / max(1, m))
        t_stat = gain / se if se > 0 else (float('inf') if gain > 0 else 0.0)
        if gain > 0 and t_stat > 1.645 and sum(diffs[w]) > 0:
            return {'submitted': True, 'successor': cands[w], 'outcome': 'confirmed gain %.4f t %.2f' % (gain, t_stat), 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'no confirmed gain', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget or runtime stop', 'n_candidates': len(cands)}
