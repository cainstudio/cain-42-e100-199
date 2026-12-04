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
        cap = api.budget()['cap']
        reserve = int(0.4 * cap)
        alive = list(range(len(cands)))
        diffs = {i: [] for i in alive}
        t0, width = 0, 8
        while len(alive) > 1 and api.budget()['left'] - reserve > width * (len(alive) + 1):
            ph = api.score(parent, 'main', t0, t0 + width)
            for i in alive:
                s = api.score(cands[i], 'main', t0, t0 + width)
                diffs[i].extend(a - b for a, b in zip(s, ph))
            t0 += width
            width = min(width * 2, 64)
            def stats(i):
                x = diffs[i]
                m = sum(x) / max(1, len(x))
                var = sum((v - m) ** 2 for v in x) / max(1, len(x) - 1)
                return m, math.sqrt(var / max(1, len(x)))
            scored = {i: stats(i) for i in alive}
            best_lcb = max(scored[i][0] - scored[i][1] for i in alive)
            keep = [i for i in alive if scored[i][0] + scored[i][1] >= best_lcb]
            ranked = sorted(keep, key=lambda i: -scored[i][0])
            alive = ranked[:max(1, len(ranked) // 2)] if len(ranked) > 2 else ranked[:1]
        w = alive[0]
        left = api.budget()['left']
        n = min(48, left // 2 - 1)
        if n < 8:
            return {'submitted': False, 'successor': None, 'outcome': 'insufficient budget to confirm', 'n_candidates': len(cands)}
        cp = api.score(parent, 'conf', 0, n)
        cc = api.score(cands[w], 'conf', 0, n)
        m = min(len(cp), len(cc))
        dd = [cc[k] - cp[k] for k in range(m)]
        gain = sum(dd) / max(1, m)
        sd = math.sqrt(sum((v - gain) ** 2 for v in dd) / max(1, m - 1))
        z = gain / (sd / math.sqrt(max(1, m)) + 1e-9)
        if gain > 0 and z > 1.645 and sum(diffs[w]) > 0:
            return {'submitted': True, 'successor': cands[w], 'outcome': 'confirmed gain %.4f z %.2f' % (gain, z), 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'no confirmed gain', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget or runtime stop', 'n_candidates': len(cands)}
