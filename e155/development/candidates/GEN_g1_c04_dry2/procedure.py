def research(api, g=None):
  g = g or {}
  try:
    parent = api.parent()
    cands = [parent] + [api.jitter(parent, 0.1) for _ in range(8)]
    scores = {i: [] for i in range(len(cands))}
    alive = list(range(len(cands)))
    start = 0
    reserve = 16
    mean = lambda i: sum(scores[i]) / len(scores[i])
    while len(alive) > 1 and api.budget()['left'] >= 4 * len(alive) + reserve and start < 32:
      for i in alive:
        scores[i] += api.score(cands[i], 'main', start, start + 4)
      start += 4
      others = sorted([i for i in alive if i != 0], key=mean, reverse=True)
      if not others:
        break
      keep = others[:max(1, len(others) // 2)]
      alive = [0] + keep
    if start == 0:
      return {'submitted': False, 'successor': None, 'outcome': 'NO_DATA', 'n_candidates': len(cands)}
    others = [i for i in alive if i != 0]
    if not others:
      return {'submitted': False, 'successor': None, 'outcome': 'NO_DATA', 'n_candidates': len(cands)}
    best = max(others, key=mean)
    m = min(len(scores[best]), len(scores[0]))
    lead = sum(scores[best][:m]) / m - sum(scores[0][:m]) / m
    if lead < g.get('lead_min', 0.0):
      return {'submitted': False, 'successor': None, 'outcome': 'CONFIRMATION_SKIPPED', 'n_candidates': len(cands)}
    cb = api.score(cands[best], 'conf', 0, 8)
    cp = api.score(parent, 'conf', 0, 8)
    if sum(cb) / len(cb) > sum(cp) / len(cp):
      return {'submitted': True, 'successor': cands[best], 'outcome': 'PROMOTED', 'n_candidates': len(cands)}
    return {'submitted': False, 'successor': None, 'outcome': 'NOT_CONFIRMED', 'n_candidates': len(cands)}
  except Exception:
    return {'submitted': False, 'successor': None, 'outcome': 'BUDGET_OR_ERROR', 'n_candidates': 0}
