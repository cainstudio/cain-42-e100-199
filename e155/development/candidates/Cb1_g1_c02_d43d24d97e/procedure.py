import math
import statistics

def paired_gain_decision(bc, pc, accept_margin):
    n = min(len(bc), len(pc))
    if n == 0:
        return False, 0.0, 0.0
    d = [bc[j] - pc[j] for j in range(n)]
    gain = sum(d) / n
    se = statistics.stdev(d) / math.sqrt(n) if n >= 2 else 0.0
    sub = (gain - se) > accept_margin
    return sub, gain, se

def research(g, api):
    parent = api.parent()
    cands = []
    try:
        d = api.diagnose(parent, "diag", 16)
        cands.extend(api.targeted(d["id"], parent))
    except Exception:
        pass
    for _ in range(6):
        try:
            cands.append(api.jitter(parent, 0.15))
        except Exception:
            pass
    n_screen = 16
    n_conf = 32
    try:
        best = None
        best_m = -1e18
        for c in cands:
            try:
                cs = api.score(c, "main", 0, n_screen)
            except Exception:
                continue
            if not cs:
                continue
            m = sum(cs) / len(cs)
            if m > best_m:
                best_m = m
                best = c
        if best is None:
            return {"submitted": False, "successor": None, "outcome": "no_candidate", "n_candidates": len(cands)}
        pc = api.score(parent, "conf", 0, n_conf)
        bc = api.score(best, "conf", 0, n_conf)
        sub, gain, se = paired_gain_decision(bc, pc, 0.0)
        if sub:
            return {"submitted": True, "successor": best, "outcome": "promoted", "n_candidates": len(cands)}
        return {"submitted": False, "successor": None, "outcome": "no_significant_gain", "n_candidates": len(cands)}
    except Exception:
        return {"submitted": False, "successor": None, "outcome": "budget_or_error", "n_candidates": len(cands)}
