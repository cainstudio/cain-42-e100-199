import math
import statistics

# Changed lines only: parent research() with the confirmation block replaced.
# Screening, targeted proposals and budget use are unchanged.
def research(g, api):
    # ... identical to parent up to and including 'best = alive[0]' and the PARENT_WON_SCREEN check ...
    pc = api.score(parent, 'conf', 0, g['conf_n'])
    bc = api.score(cands[best], 'conf', 0, g['conf_n'])
    d = [b - p for b, p in zip(bc, pc)]
    n = len(d)
    gain = sum(d) / n
    se = (statistics.stdev(d) / math.sqrt(n)) if n > 1 else 0.0
    z = g.get('z_conf', 1.0)
    sub = gain > g['accept_margin'] + z * se
    return {'submitted': sub, 'successor': cands[best] if sub else None,
            'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
