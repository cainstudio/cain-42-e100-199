import math
import random

ACCEPT_MARGIN = 0.0

def _lcb(diffs, k):
    n = len(diffs)
    if n == 0:
        return -1e9
    m = sum(diffs) / n
    if n < 2:
        return m
    v = sum((x - m) ** 2 for x in diffs) / (n - 1)
    return m - k * math.sqrt(v) / math.sqrt(n)

def _pair(a, b):
    return [x - y for x, y in zip(a, b)]

def research(g, api):
    rng = random.Random(1)
    parent = api.parent()
    left = lambda: api.budget()['left']
    cands = []
    if left() > 60:
        d = api.diagnose(parent, 'diag', 20)
        cands.extend(api.targeted(d['id'], parent))
    while len(cands) < 8 and left() > 200:
        cands.append(api.jitter(parent, 0.2, True, 0.35))
    cands = cands[:8]
    if not cands or left() < 120:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': len(cands)}
    base_main = api.score(parent, 'main', 0, 20)
    screen = []
    for c in cands:
        if left() < 120:
            break
        s = api.score(c, 'main', 0, 20)
        screen.append((sum(_pair(s, base_main)) / 20.0, c))
    screen.sort(key=lambda t: -t[0])
    finalists = [c for _, c in screen[:2]]
    best = None
    best_lcb = -1e9
    for f in finalists:
        diffs = []
        for b in range(4):
            if left() < 40:
                break
            start = 20 * b
            end = start + 20
            pb = api.score(parent, 'conf', start, end)
            cs = api.score(f, 'conf', start, end)
            diffs.extend(_pair(cs, pb))
        if len(diffs) >= 20:
            l = _lcb(diffs, 1.0)
            if l > best_lcb:
                best_lcb = l
                best = f
    if best is not None and best_lcb > ACCEPT_MARGIN:
        return {'submitted': True, 'successor': best, 'outcome': 'lcb_pass', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'no_promotion', 'n_candidates': len(cands)}
