import math
import random

def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0

def research(g, api):
    parent = api.parent()
    n_cand = 0
    try:
        d = api.diagnose(parent, "main", 40)
        cands = list(api.targeted(d["id"], parent))
        for _ in range(8):
            cands.append(api.jitter(parent, 0.1, True, 0.35))
        p_main = api.score(parent, "main", 0, 40)
        best, best_gain = None, 0.0
        for c in cands:
            n_cand += 1
            s = api.score(c, "main", 0, 40)
            gain = _mean([a - b for a, b in zip(s, p_main)])
            if gain > best_gain:
                best, best_gain = c, gain
        if best is None:
            return {"submitted": False, "successor": None, "outcome": "NO_CANDIDATE", "n_candidates": n_cand}
        p_conf = api.score(parent, "conf", 0, 60)
        c_conf = api.score(best, "conf", 0, 60)
        diffs = [a - b for a, b in zip(c_conf, p_conf)]
        conf_gain = _mean(diffs)
        h = len(diffs) // 2
        accept_margin = 0.01
        ok = conf_gain > accept_margin and _mean(diffs[:h]) > 0 and _mean(diffs[h:]) > 0
        if ok:
            return {"submitted": True, "successor": best, "outcome": "CONFIRMED", "n_candidates": n_cand}
        return {"submitted": False, "successor": None, "outcome": "CONFIRMATION_REJECTED", "n_candidates": n_cand}
    except Exception:
        return {"submitted": False, "successor": None, "outcome": "BUDGET_EXCEEDED_OR_ERROR", "n_candidates": n_cand}
