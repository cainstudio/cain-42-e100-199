"""CAIN-42 E152 operator library (generated; read-only in the sandbox)."""


def g1_Ccur1_mech_farthest_pool(g, api, parent, props):
    """Oversample jitter candidates and greedily pick the most distant ones (max-min distance to chosen set and parent)."""
    over = max(1, int(g.get('oversample', 3)))
    pool = []
    tries = 0
    while len(pool) < over * max(1, g['n_prop'] - len(props)) and tries < 20 * g['n_prop'] * over:
        tries += 1
        pool.append(api.jitter(parent, g['sigma'], genes=True, p_gene=g['p_gene']))
    chosen = list(props)
    need = g['n_prop'] - len(chosen)
    while need > 0 and pool:
        if chosen:
            best_j = max(range(len(pool)), key=lambda j: min((api.dist(pool[j], q) for q in chosen + [parent])))
        else:
            best_j = max(range(len(pool)), key=lambda j: api.dist(pool[j], parent))
        chosen.append(pool.pop(best_j))
        need -= 1
    return chosen
