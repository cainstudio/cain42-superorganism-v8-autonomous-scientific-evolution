"""RECUR-8. One lineage per seed: G0 to G6 with controls. Arms that are compared get the same number of paired evaluations.
Search uses strings and byte vectors. The graph domain is never used before G6. Usage: run_recursion.py <first> <last> <step> <evaluations per phase> <out.jsonl>"""
import sys, json, time, itertools, random, os, resource
from organism8 import *
a, b, st, E, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; NT, GR = 10, 'graph_state_dev'; ALL = DEV + (GR,)
done = {json.loads(l)['seed'] for l in open(out)} if os.path.exists(out) else set(); cache = {}; NOINV = dict(r1=0, r2=0)
FIXED = dict(PLAIN=(PLAIN, 0), HAND=(dict(V6_G2, laws=0, **NOINV), 1), HAND_AUTHOR=(dict(AUTHOR, **NOINV), 1), AUTHOR=(AUTHOR, 0), GUIDED=(GUIDED, 0))
def test(th, sup=0):
    """Test streams are shared by all arms and lineages. Their seeds are never used during search."""
    k = json.dumps([th, sup], sort_keys=True)
    if k not in cache: cache[k] = [[stream(DOMAINS[d], tasks(DOMAINS[d], 900000 + i, 24, DEPTHS), th, 900000 + i, unit=UNIT, supplied=DOMAINS[d].handwritten_inverses() if sup else None)['solved'] for i in range(NT)] for d in ALL]
    return cache[k]
for seed in range(a, b + 1, st):
    if seed in done: continue
    t0 = time.time(); cpu = time.process_time(); R = {}; OPS = {}; ACC = {}
    def go(name, parent, w, temp, log, ph, kind='edit', **k):      # arms of one generation see the same task stream and random numbers
        rng = random.Random(f'{seed}|{ph}'); sd = itertools.count(1_000_000 + seed * 10_000 + ph * 1_000); th, ops, acc = phase(parent, w, temp, rng, sd, log, E, kind, **k); R[name] = th; OPS[name] = ops; ACC[name] = acc; return th, log
    R['G0'] = dict(V6_G2); g3, L3 = go('G3', dict(V6_G2), None, 1, [], 3)
    w4 = fit(L3, 4.); g4, L4 = go('G4', g3, w4, .3, list(L3), 4)                                   # G4: proposals learned from G3's log
    r, t = tune(L4, len(L3)); w5 = fit(L4, r); g5, L5 = go('G5', g4, w5, t, list(L4), 5)           # G5: the learning settings themselves are chosen on G4's log
    go('FIXED_IMPROVER_G5', g4, w4, .3, list(L4), 5)
    n4, M4 = go('NONREC_G4', g3, None, 1, list(L3), 4); n5, _ = go('NONREC_G5', n4, None, 1, list(M4), 5)
    q = random.Random(f'{seed}|s'); d = [x[2] for x in L3]; q.shuffle(d); SL = [(p, c, y) for (p, c, _), y in zip(L3, d)]
    s4, S4 = go('SCRAMBLED_G4', g3, fit(SL, 4.), .3, list(SL), 4); d = [x[2] for x in S4]; q.shuffle(d); go('SCRAMBLED_G5', s4, fit([(p, c, y) for (p, c, _), y in zip(S4, d)], 4.), .3, list(S4), 5)
    go('NO_INHERIT_G5', dict(V6_G2), w5, t, list(L4), 5)                                              # keeps the learned proposer, drops the inherited policy
    x, lg = dict(V6_G2), []
    for ph in (3, 4, 5): x, lg = go(f'RANDOM_G{ph}', x, None, 1, lg, ph, 'random')
    r6, t6 = tune(L5, len(L4)); w6 = fit(L5, r6); G = dict(doms=(GR,), n=32)                           # G6: does the learned improver work on a domain it never saw?
    go('G6_TRANSFERRED_IMPROVER', dict(V6_G2), w6, t6, [], 6, **G); go('G6_UNTRAINED_IMPROVER', dict(V6_G2), None, 1, [], 6, **G)
    T = {k: test(v) for k, v in R.items()}
    for k, v in FIXED.items(): T[k] = test(*v)
    row = dict(seed=seed, evals_per_phase=E, policies=R, test=T, ops=OPS, accepted=ACC, g5_settings=[r, t], g6_settings=[r6, t6], log=[[p, c, y] for p, c, y in L5], wall=round(time.time() - t0, 1), cpu=round(time.process_time() - cpu, 1), peak_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
    with open(out, 'a') as f: f.write(json.dumps(row) + '\n')
    print(seed, {k: [round(sum(x) / NT / 24, 3) for x in v] for k, v in T.items()}, row['g5_settings'], row['cpu'], row['peak_mb'], flush=True)
