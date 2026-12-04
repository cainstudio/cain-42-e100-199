import math
import statistics

def research(g, api):
    parent = api.parent()
    n_cand = int(g.get('n_cand', 8))
    screen_n = int(g.get('screen_n', 20))
    conf_n = int(g.get('conf_n', 40))
    sigma = g.get('sigma', 0.2)
    margin = g.get('accept_margin', 0.0)
    z = g.get('z_conf', 1.0)
    no = {'submitted': False, 'successor': None, 'outcome': 'NO_SUBMIT', 'n_candidates': 0}
    try:
        if api.budget()['left'] < screen_n + conf_n * 2:
            no['outcome'] = 'BUDGET_TOO_LOW'
            return no
        pscr = api.score(parent, 'main', 0, screen_n)
        cands = []
        for _ in range(n_cand):
            if api.budget()['left'] < screen_n + 2 * conf_n:
                break
            cands.append(api.jitter(parent, sigma))
        best, best_gain = None, None
        for c in cands:
            if api.budget()['left'] < screen_n + 2 * conf_n:
                break
            cs = api.score(c, 'main', 0, screen_n)
            gain = sum(b - p for b, p in zip(cs, pscr)) / max(1, len(pscr))
            if best_gain is None or gain > best_gain:
                best, best_gain = c, gain
        no['n_candidates'] = len(cands)
        if best is None or best_gain <= 0:
            no['outcome'] = 'SCREEN_REJECTED'
            return no
        if api.budget()['left'] < 2 * conf_n:
            no['outcome'] = 'BUDGET_TOO_LOW_CONF'
            return no
        pc = api.score(parent, 'conf', 0, conf_n)
        bc = api.score(best, 'conf', 0, conf_n)
        d = [b - p for b, p in zip(bc, pc)]
        n = len(d)
        gain = sum(d) / n
        se = (statistics.stdev(d) / math.sqrt(n)) if n > 1 else 0.0
        sub = gain > margin + z * se
        return {'submitted': sub, 'successor': best if sub else None,
                'outcome': 'SUBMITTED' if sub else 'CONFIRMATION_REJECTED',
                'n_candidates': len(cands)}
    except Exception:
        no['outcome'] = 'ERROR_NO_SUBMIT'
        return no
