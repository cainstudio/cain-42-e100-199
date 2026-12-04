import math, random

def _mean(v):
    return sum(v) / len(v) if v else 0.0

def research(g, api):
    n_screen = 32
    conf_n = 32
    margin = 0.01
    n_jit = 6
    top_k = 3
    parent = api.parent()
    made = 0
    try:
        diag = api.diagnose(parent, 'main', n_screen)
        cands = list(api.targeted(diag['id'], parent) or [])
        for i in range(n_jit):
            sigma = 0.05 if i % 2 == 0 else 0.15
            cands.append(api.jitter(parent, sigma, genes=True, p_gene=0.35))
        made = len(cands)
        p_main = api.score(parent, 'main', 0, n_screen)
        scored = []
        for c in cands:
            if api.budget()['left'] < n_screen:
                break
            s = api.score(c, 'main', 0, n_screen)
            scored.append((_mean([a - b for a, b in zip(s, p_main)]), c))
        scored.sort(key=lambda t: -t[0])
        for gain, c in scored[:top_k]:
            if gain <= margin:
                continue
            if api.budget()['left'] < 2 * conf_n:
                break
            p1 = api.score(parent, 'conf', 0, conf_n)
            w1 = api.score(c, 'conf', 0, conf_n)
            if _mean([a - b for a, b in zip(w1, p1)]) <= margin:
                continue
            if api.budget()['left'] < 2 * conf_n:
                break
            p2 = api.score(parent, 'conf', conf_n, 2 * conf_n)
            w2 = api.score(c, 'conf', conf_n, 2 * conf_n)
            pooled = _mean([a - b for a, b in zip(w1 + w2, p1 + p2)])
            if pooled > margin:
                return {'submitted': True, 'successor': c, 'outcome': 'PROMOTED', 'n_candidates': made}
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CONFIRMED_WINNER', 'n_candidates': made}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_EXCEEDED_OR_ERROR', 'n_candidates': made}
