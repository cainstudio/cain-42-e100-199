"""CAIN-42 E152 operator library (generated; read-only in the sandbox)."""


import math

def g2_Con2_gains(a, b):
    return [x - y for x, y in zip(a, b)]

def g2_Con2_mean(v):
    return sum(v) / len(v) if v else 0.0

def g2_Con2_mech_jitter_candidates(api, parent, sigma, k):
    """Draw k independent jittered variants of parent using default gene settings."""
    return [api.jitter(parent, sigma) for _ in range(k)]

def g2_Con2_mech_flat_main_screen(api, parent, cands, main_n):
    """Score parent and all candidates once on the full main pool; return mean gain per candidate."""
    p_main = api.score(parent, 'main', 0, main_n)
    c_main = [api.score(c, 'main', 0, main_n) for c in cands]
    return [g2_Con2_mean(g2_Con2_gains(c, p_main)) for c in c_main]

def g2_Con2_mech_pick_best(means):
    """Index of the highest mean gain, first index on ties."""
    return max(range(len(means)), key=lambda i: means[i])

def g2_Con2_mech_two_stage_confirm(api, parent, cfg, conf_n, extra, margin):
    """Confirm cfg on the conf pool, pooling an extra conf batch when budget allows. Returns outcome string."""
    p_conf = api.score(parent, 'conf', 0, conf_n)
    c_conf = api.score(cfg, 'conf', 0, conf_n)
    if g2_Con2_mean(g2_Con2_gains(c_conf, p_conf)) <= margin:
        return 'base_conf_reject'
    pooled_p = list(p_conf)
    pooled_c = list(c_conf)
    if extra > 0 and api.budget()['left'] >= 2 * extra:
        p_ext = api.score(parent, 'conf', conf_n, conf_n + extra)
        c_ext = api.score(cfg, 'conf', conf_n, conf_n + extra)
        pooled_p += list(p_ext)
        pooled_c += list(c_ext)
    if g2_Con2_mean(g2_Con2_gains(pooled_c, pooled_p)) > margin:
        return 'promoted'
    return 'pooled_conf_reject'
