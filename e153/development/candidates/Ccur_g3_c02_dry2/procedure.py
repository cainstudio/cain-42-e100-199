import math
import random

def _paired(a, b):
    gains = [y - x for x, y in zip(a, b)]
    n = len(gains)
    if n == 0:
        return 0.0, float('-inf'), 0
    m = sum(gains) / n
    if n < 2:
        return m, float('-inf'), n
    v = sum((x - m) ** 2 for x in gains) / (n - 1)
    return m, m - 1.645 * math.sqrt(v / n), n

def research(g, api):
    margin = g.get('accept_margin', 0.0)
    parent = api.parent()
    try:
        k_screen = 8
        m_conf = 16
        d = api.diagnose(parent, 'diag', 24)
        cands = list(api.targeted(d['id'], parent))[:6]
        while len(cands) < 10:
            cands.append(api.jitter(parent, 0.1, True, 0.35))
        p_diag = api.score(parent, 'diag', 0, k_screen)
        ranked = []
        for c in cands:
            s = api.score(c, 'diag', 0, k_screen)
            mg, lcb, n = _paired(p_diag, s)
            ranked.append((mg, c))
        ranked.sort(key=lambda t: -t[0])
        p_conf = api.score(parent, 'conf', 0, m_conf)
        best = None
        for mg, c in ranked[:2]:
            s_conf = api.score(c, 'conf', 0, m_conf)
            gm, lcb, n = _paired(p_conf, s_conf)
            if gm > margin and lcb > 0.0 and n >= 2:
                best = (gm, c)
                break
        if best is None:
            return {'submitted': False, 'successor': None, 'outcome': 'no_candidate_passed_confirmation', 'n_candidates': len(cands)}
        return {'submitted': True, 'successor': best[1], 'outcome': 'promoted_gain_%.4f' % best[0], 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_exceeded_or_error', 'n_candidates': 0}
