import random
import statistics

def research(g, api):
    rng = random.Random(12345)
    P = {'sigma': 0.3, 'p_gene': 0.35, 'n_prop': 8, 'diversity': 0.1, 'n_screen': 16, 'margin': 0.02}
    if g:
        P.update(g)
    parent = api.parent()
    def left():
        return api.budget()['left']
    if left() < 2 * P['n_screen'] + 4:
        return {'submitted': False, 'successor': None, 'outcome': 'insufficient_budget', 'n_candidates': 0}
    base_mean = statistics.fmean(api.score(parent, 'main', 0, P['n_screen']))
    props = []
    tries = 0
    while len(props) < P['n_prop'] and tries < 10 * P['n_prop'] and left() > P['n_screen'] + 2:
        tries += 1
        sigma_i = P['sigma'] * rng.choice([0.5, 1.0, 2.0])
        c = api.jitter(parent, sigma_i, genes=True, p_gene=P['p_gene'])
        thr = P['diversity'] if tries < 10 * P['n_prop'] else P['diversity'] * 0.5
        if thr and any(api.dist(c, q) < thr for q in props):
            continue
        props.append(c)
    scored = []
    for c in props:
        if left() < P['n_screen'] + 2:
            break
        scored.append((statistics.fmean(api.score(c, 'main', 0, P['n_screen'])), c))
    if not scored:
        return {'submitted': False, 'successor': None, 'outcome': 'no_candidates', 'n_candidates': len(props)}
    scored.sort(key=lambda t: -t[0])
    best_m, best = scored[0]
    if best_m <= base_mean + P['margin']:
        return {'submitted': False, 'successor': None, 'outcome': 'no_screen_improvement', 'n_candidates': len(props)}
    n_conf = min(16, left() // 2)
    if n_conf < 4:
        return {'submitted': False, 'successor': None, 'outcome': 'unconfirmed', 'n_candidates': len(props)}
    pc = statistics.fmean(api.score(parent, 'conf', 0, n_conf))
    bc = statistics.fmean(api.score(best, 'conf', 0, n_conf))
    if bc > pc + P['margin']:
        return {'submitted': True, 'successor': best, 'outcome': 'confirmed', 'n_candidates': len(props)}
    return {'submitted': False, 'successor': None, 'outcome': 'conf_not_better', 'n_candidates': len(props)}
