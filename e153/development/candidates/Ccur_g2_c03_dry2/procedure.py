import math, random, statistics

def research(api, g=None):
    g = g or {}
    accept_margin = g.get('accept_margin', 0.0)
    z = g.get('conf_z', 1.0)
    conf_n = int(g.get('conf_n', 20))
    screen_n = int(g.get('screen_n', 20))
    k = int(g.get('k', 6))
    sigma = g.get('sigma', 0.1)
    n_cands = k + 1

    def left():
        try:
            b = api.budget()
            return b.get('left', 0)
        except Exception:
            return 0

    def safe_score(cfg, pool, a, b):
        try:
            s = api.score(cfg, pool, a, b)
            return list(s) if s is not None else []
        except Exception:
            return None

    def no_sub(outcome, n):
        return {'submitted': False, 'successor': None, 'outcome': outcome, 'n_candidates': n}

    if left() < n_cands * screen_n + 2 * conf_n:
        return no_sub('budget_or_error', 0)

    try:
        parent = api.parent()
    except Exception:
        return no_sub('budget_or_error', 0)

    cands = [parent]
    for _ in range(k):
        try:
            cands.append(api.jitter(parent, sigma))
        except Exception:
            break

    scored = []
    for c in cands:
        s = safe_score(c, 'main', 0, screen_n)
        if not s:
            continue
        scored.append((sum(s) / len(s), c))
    if not scored:
        return no_sub('budget_or_error', len(cands))

    best_mean, best = max(scored, key=lambda t: t[0])
    if best is parent:
        return no_sub('no_improvement', len(cands))

    if left() < 2 * conf_n:
        return no_sub('budget_or_error', len(cands))

    bc = safe_score(best, 'conf', 0, conf_n)
    pc = safe_score(parent, 'conf', 0, conf_n)
    if not bc or not pc:
        return no_sub('budget_or_error', len(cands))

    m = min(len(bc), len(pc))
    if m < 2:
        return no_sub('rejected', len(cands))
    d = [bc[i] - pc[i] for i in range(m)]
    gain = statistics.mean(d)
    se = statistics.stdev(d) / math.sqrt(m)
    sub = gain > accept_margin and gain - z * se > 0
    return {'submitted': sub, 'successor': best if sub else None, 'outcome': 'accepted' if sub else 'rejected', 'n_candidates': len(cands)}
