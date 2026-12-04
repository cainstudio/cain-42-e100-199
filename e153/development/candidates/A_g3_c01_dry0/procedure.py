def research(g, api):
    import random, math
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
    def shrunk(xs):
        n = len(xs)
        if n == 0:
            return -1e9
        m = sum(xs) / n
        if n < 2:
            return m
        v = sum((x - m) ** 2 for x in xs) / (n - 1)
        return m / math.sqrt(v / (n + 2) + 1e-9)
    try:
        alive = list(range(len(cands)))
        diffs = {i: [] for i in alive}
        t0, width = 0, 8
        while len(alive) > 2 and api.budget()['left'] > width * (len(alive) + 1) + 40:
            ph = api.score(parent, 'main', t0, t0 + width)
            for i in alive:
                s = api.score(cands[i], 'main', t0, t0 + width)
                diffs[i].extend(a - b for a, b in zip(s, ph))
            t0 += width
            width = min(width * 2, 64)
            ranked = sorted(alive, key=lambda i: -shrunk(diffs[i]))
            alive = ranked[:max(2, len(ranked) // 2)]
        finalists = sorted(alive, key=lambda i: -shrunk(diffs[i]))[:2]
        left = api.budget()['left']
        n = min(48, left // 3 - 1)
        if n < 8 or not finalists:
            return {'submitted': False, 'successor': None, 'outcome': 'insufficient budget to confirm', 'n_candidates': len(cands)}
        cp = api.score(parent, 'conf', 0, n)
        best = None
        for w in finalists:
            cc = api.score(cands[w], 'conf', 0, n)
            m = min(len(cp), len(cc))
            if m == 0:
                continue
            gain = sum(cc[k] - cp[k] for k in range(m)) / m
            if gain > 0 and shrunk(diffs[w]) > 0 and (best is None or gain > best[1]):
                best = (w, gain)
        if best is not None:
            return {'submitted': True, 'successor': cands[best[0]], 'outcome': 'confirmed gain %.4f' % best[1], 'n_candidates': len(cands)}
        return {'submitted': False, 'successor': None, 'outcome': 'no confirmed gain', 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget or runtime stop', 'n_candidates': len(cands)}
