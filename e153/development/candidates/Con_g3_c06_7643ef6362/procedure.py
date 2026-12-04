import math
import random

def _gains(a, b):
    return [x - y for x, y in zip(a, b)]

def _mean(v):
    return sum(v) / len(v) if v else 0.0

def mech_jitter_candidates(api, parent, sigma, k):
    return [api.jitter(parent, sigma) for _ in range(k)]

def mech_split_main_screen(api, parent, cands, main_n):
    half = max(1, main_n // 2)
    p_a = api.score(parent, 'main', 0, half)
    p_b = api.score(parent, 'main', half, 2 * half)
    c_a = [api.score(c, 'main', 0, half) for c in cands]
    c_b = [api.score(c, 'main', half, 2 * half) for c in cands]
    gain_a = [_mean(_gains(c, p_a)) for c in c_a]
    gain_b = [_mean(_gains(c, p_b)) for c in c_b]
    return gain_a, gain_b

def mech_pick_best(means):
    return max(range(len(means)), key=lambda i: means[i])

def mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin):
    p_conf = api.score(parent, 'conf', 0, conf_n)
    c_conf = api.score(cfg, 'conf', 0, conf_n)
    if _mean(_gains(c_conf, p_conf)) <= margin:
        return 'base_conf_reject'
    pooled_p = list(p_conf)
    pooled_c = list(c_conf)
    if extra > 0 and api.budget()['left'] >= 2 * extra:
        p_ext = api.score(parent, 'conf', conf_n, conf_n + extra)
        c_ext = api.score(cfg, 'conf', conf_n, conf_n + extra)
        pooled_p += list(p_ext)
        pooled_c += list(c_ext)
    if _mean(_gains(pooled_c, pooled_p)) > margin:
        return 'promoted'
    return 'pooled_conf_reject'

def research(g, api):
    margin = g.get('accept_margin', 0.0)
    main_n = g.get('main_n', 40)
    conf_n = g.get('conf_n', 40)
    k = g.get('k', 8)
    sigma = g.get('sigma', 0.1)
    extra = conf_n // 2
    parent = api.parent()
    cands = []
    try:
        cands = mech_jitter_candidates(api, parent, sigma, k)
        gain_a, gain_b = mech_split_main_screen(api, parent, cands, main_n)
        best = mech_pick_best(gain_a)
        if gain_a[best] <= margin or gain_b[best] <= margin:
            return {'submitted': False, 'successor': None, 'outcome': 'no_main_gain', 'n_candidates': len(cands)}
        cfg = cands[best]
        outcome = mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin)
        sub = outcome == 'promoted'
        return {'submitted': sub, 'successor': cfg if sub else None, 'outcome': outcome, 'n_candidates': len(cands)}
    except Exception:
        return {'submitted': False, 'successor': None, 'outcome': 'budget_or_error', 'n_candidates': len(cands)}
