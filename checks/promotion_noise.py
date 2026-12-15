"""Exploratory, after the fact: are the improver's promotion decisions reliable?
Takes edits from CHAMPION-8's log, measures each again on many fresh streams, and compares with the score the improver saw.
Usage: promotion_noise.py <source folder> <champion8.json> <out.json> [edits] [fresh streams per domain]"""
import sys, os, json, random
sys.dont_write_bytecode = True; src, log, out = map(os.path.abspath, sys.argv[1:4]); ne, ns = int(sys.argv[4]), int(sys.argv[5]); sys.path.insert(0, src); os.chdir(src)
from organism8 import *
L = json.load(open(log))['log']; q = random.Random('noise'); up = [x for x in L if x[2] > 0]; dn = [x for x in L if x[2] <= 0]; pick = [('accepted', x) for x in up] + [('rejected', x) for x in q.sample(dn, max(0, ne - len(up)))]; res = []; cache = {}
def many(th):
    k = json.dumps(th, sort_keys=True)
    if k not in cache: cache[k] = [fitness(th, 8_000_000 + i, 16)[0] for i in range(ns)]
    return cache[k]
for kind, (p, c, d) in pick:
    a, b = many(p), many(c); res.append(dict(kind=kind, seen=d, true=round(sum(y - x for x, y in zip(a, b)) / ns, 3), edit={g: [p[g], c[g]] for g in c if c[g] != p[g]})); print(res[-1], flush=True)
json.dump(dict(streams_per_domain=ns, seen_on='32 tasks per domain', true_on=f'{ns} x 16 tasks per domain, 2 domains', edits=res), open(out, 'w'), indent=1)
