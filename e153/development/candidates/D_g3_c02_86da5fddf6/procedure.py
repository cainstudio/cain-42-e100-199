import math, random
def research(g, api):
    gg = {'diag_n': 30, 'screen_n': 40, 'conf_n': 60, 'accept_margin': 0.01, 'n_jit': 6, 'sigma': 0.2}
    gg.update(g or {})
    g = gg
    parent = api.parent()
    if api.budget()['left'] < g['diag_n'] + g['screen_n'] + 2 * g['conf_n']:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_BUDGET', 'n_candidates': 0}
    d = api.diagnose(parent, 'diag', g['diag_n'])
    props = list(api.targeted(d['id'], parent))
    props += [api.jitter(parent, g['sigma']) for _ in range(g['n_jit'])]
    if not props:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_CANDIDATES', 'n_candidates': 0}
    pm = api.score(parent, 'main', 0, g['screen_n'])
    pmean = sum(pm) / len(pm)
    scores = []
    for c in props:
        if api.budget()['left'] < g['screen_n'] + 2 * g['conf_n']:
            break
        s = api.score(c, 'main', 0, g['screen_n'])
        scores.append(sum(s) / len(s))
    if not scores:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_BUDGET', 'n_candidates': len(props)}
    cands = props[:len(scores)]
    best = max(range(len(scores)), key=lambda i: scores[i])
    if scores[best] <= pmean:
        return {'submitted': False, 'successor': None, 'outcome': 'SCREEN_REJECTED', 'n_candidates': len(props)}
    if api.budget()['left'] < 2 * g['conf_n']:
        return {'submitted': False, 'successor': None, 'outcome': 'NO_BUDGET', 'n_candidates': len(props)}
    pc = api.score(parent, 'conf', 0, g['conf_n'])
    bc = api.score(cands[best], 'conf', 0, g['conf_n'])
    dd = [b - p for b, p in zip(bc, pc)]
    gain = sum(dd) / len(dd)
    pos = sum(1 for x in dd if x > 0) / len(dd)
    sub = gain > g['accept_margin'] and pos >= 0.6
    return {'submitted': sub, 'successor': cands[best] if sub else None, 'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED', 'n_candidates': len(props)}
