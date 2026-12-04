import math, random, statistics

def lcb_gate(bc, pc, z=1.0, margin=0.0):
    diffs = [b - p for b, p in zip(bc, pc)]
    m = sum(diffs) / len(diffs)
    sd = statistics.pstdev(diffs) if len(diffs) > 1 else 0.0
    lcb = m - z * sd / math.sqrt(len(diffs))
    return (lcb > margin), m, lcb

def run(api):
    parent = api.parent()
    cands = []
    try:
        for _ in range(4):
            cands.append(api.jitter(parent, 0.2))
        pc = api.score(parent, "conf", 0, 8)
        best = None
        best_lcb = -1e9
        for c in cands:
            bc = api.score(c, "conf", 0, 8)
            ok, m, lcb = lcb_gate(bc, pc, 1.0, 0.0)
            if ok and lcb > best_lcb:
                best = c
                best_lcb = lcb
        if best is None:
            return {"submitted": False, "successor": None, "outcome": "no_candidate_passed", "n_candidates": len(cands)}
        return {"submitted": True, "successor": best, "outcome": "lcb_pass", "n_candidates": len(cands)}
    except Exception:
        return {"submitted": False, "successor": None, "outcome": "budget_or_error", "n_candidates": len(cands)}

def research(g, api):
    return run(api)
