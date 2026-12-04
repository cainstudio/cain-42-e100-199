import math
import statistics

def paired_gain(bc, pc):
    diffs = [b - p for b, p in zip(bc, pc)]
    gain = sum(diffs) / len(diffs)
    se = statistics.stdev(diffs) / math.sqrt(len(diffs)) if len(diffs) > 1 else float('inf')
    return gain, se

def research(g, api):
    parent = api.parent()
    left = api.budget()['left']
    n = min(40, left // 3)
    if n < 2:
        return {'submitted': False, 'successor': None, 'outcome': 'no_budget', 'n_candidates': 0}
    cand = api.jitter(parent, 0.1)
    pc = api.score(parent, 'conf', 0, n)
    bc = api.score(cand, 'conf', 0, n)
    gain, se = paired_gain(bc, pc)
    sub = (gain - 1.0 * se) > 0.0
    if sub:
        return {'submitted': True, 'successor': cand, 'outcome': 'promoted', 'n_candidates': 1}
    return {'submitted': False, 'successor': None, 'outcome': 'rejected', 'n_candidates': 1}
