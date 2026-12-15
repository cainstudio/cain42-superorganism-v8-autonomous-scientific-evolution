"""One long run of the improver from the best hand-chosen policy. Usage: run_champion.py <rounds> <evaluations per round> <out.json>"""
import sys, json, itertools
from organism8 import *
K, E, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; th, log, w, r, t = dict(GUIDED), [], None, 4., .3; hist = []; rng = random.Random('champion'); sd = itertools.count(5_000_000)
for k in range(K):
    n0 = len(log); th, ops, acc = phase(th, w, t, rng, sd, log, E, n=32); hist.append(dict(round=k, accepted=acc, ops=ops, policy=dict(th), settings=[r, t])); print(k, acc, {g: v for g, v in th.items() if v != GUIDED[g]}, flush=True)
    if n0: r, t = tune(log, n0)
    w = fit(log, r); json.dump(dict(policy=th, history=hist, log=[[p, c, y] for p, c, y in log]), open(out, 'w'))
