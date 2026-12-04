import math
import random
import statistics

def research(g, api):
    parent = api.parent()
    left = api.budget()['left']
    k = 6
    conf_n = max(2, min(16, left // 6))
    screen_n = max(1, (left - 2 * conf_n) // (k + 1))
    try:
        props = [api.jitter(parent, 0.2) for _ in range(k)]
        pp = api.score(parent, 'main', 0, screen_n)
        best = None
        best_m = -float('inf')
        for c in props:
            s = api.score(c, 'main', 0, screen_n)
            m = sum(s) / len(s)
            if m > best_m:
                best, best_m = c, m
        if best is None:
            return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATE', 'n_candidates': len(props)}
        pc = api.score(parent, 'conf', 0, conf_n)
        bc = api.score(best, 'conf', 0, conf_n)
        d = [b - p for b, p in zip(bc, pc)]
        mu = sum(d) / len(d)
        se = statistics.stdev(d) / math.sqrt(len(d)) if len(d) > 1 else float('inf')
        sub = (mu - se) > 0.0
        return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_OR_ERROR', 'n_candidates': 0}
