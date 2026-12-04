def mech_farthest_pool(g, api, parent, props):
    over = max(1, int(g.get("oversample", 3)))
    pool = []
    tries = 0
    while len(pool) < over * max(1, g["n_prop"] - len(props)) and tries < 20 * g["n_prop"] * over:
        tries += 1
        pool.append(api.jitter(parent, g["sigma"], genes=True, p_gene=g["p_gene"]))
    cap = g.get("max_dist")
    if cap is not None:
        near = [c for c in pool if api.dist(c, parent) <= cap]
        if len(near) >= max(1, g["n_prop"] - len(props)):
            pool = near
    chosen = list(props)
    need = g["n_prop"] - len(chosen)
    while need > 0 and pool:
        if chosen:
            best_j = max(range(len(pool)), key=lambda j: min(api.dist(pool[j], q) for q in chosen + [parent]))
        else:
            best_j = max(range(len(pool)), key=lambda j: api.dist(pool[j], parent))
        chosen.append(pool.pop(best_j))
        need -= 1
    return chosen

def _mean(xs):
    return sum(xs) / len(xs) if xs else float("-inf")

def research(g, api):
    n_cand = 0
    batch = int(g.get("batch", 20))
    conf_n = int(g.get("conf_n", 40))
    rounds = int(g.get("rounds", 3))
    margin = float(g.get("margin", 0.0))
    try:
        parent = api.parent()
        parent_main = _mean(api.score(parent, "main", 0, batch))
        best = parent
        best_main = parent_main
        for _ in range(rounds):
            props = mech_farthest_pool(g, api, best, [])
            scored = []
            for c in props:
                n_cand += 1
                s = _mean(api.score(c, "main", 0, batch))
                scored.append((s, c))
            if not scored:
                continue
            scored.sort(key=lambda t: t[0], reverse=True)
            top_s, top = scored[0]
            if top_s > best_main:
                best, best_main = top, top_s
        if best is parent:
            return {"submitted": False, "successor": None, "outcome": "no_candidate_beat_parent", "n_candidates": n_cand}
        conf_c = _mean(api.score(best, "conf", 0, conf_n))
        conf_p = _mean(api.score(parent, "conf", 0, conf_n))
        if conf_c - conf_p > margin:
            return {"submitted": True, "successor": best, "outcome": "confirmed", "n_candidates": n_cand}
        return {"submitted": False, "successor": None, "outcome": "not_confirmed", "n_candidates": n_cand}
    except Exception:
        return {"submitted": False, "successor": None, "outcome": "budget_exceeded_or_error", "n_candidates": n_cand}
