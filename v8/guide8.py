"""Self-taught guide. The organism samples its own random programs, measures simple properties of their inputs and outputs,
and learns which operators go with which properties. No solved task and no task label is used. Every operation is charged.
Prior art: DeepCoder (Balog et al. 2017), property signatures (Odena and Sutton 2020), DreamCoder's dream phase (Ellis et al. 2021)."""
import random, math, collections
from core8 import *
def seq(v): return [ord(c) for c in v] if isinstance(v, str) else list(v)
def vec_props(x, y):
    x, y = seq(x), seq(y); n = min(len(x), len(y)); same = len(x) == len(y); dx = [b - a for a, b in zip(x, x[1:])]; dy = [b - a for a, b in zip(y, y[1:])]; sx, sy = sorted(x), sorted(y); c = lambda q: len(set(q)) <= 1; lo = lambda q: sorted(v & 95 for v in q)
    return (same, len(y) > len(x), len(y) - len(x) == 2, same and sx == sy, same and lo(x) == lo(y), n > 0 and x[0] == y[0], n > 0 and x[-1] == y[-1], n > 0 and x[0] == y[-1], n > 0 and x[-1] == y[0], same and c([(b - a) & 255 for a, b in zip(x, y)]), same and c([(a + b) & 255 for a, b in zip(x, y)]),
            same and c([a ^ b for a, b in zip(x, y)]), same and c([(a - b) & 255 for a, b in zip(x, y[::-1])]), same and c([a ^ b for a, b in zip(x, y[::-1])]), same and sorted(dx) == sorted(dy), same and sorted(dx) == sorted(-v for v in dy), len(set(x)) == len(set(y)), bool(y) and max(y) < 128, bool(y) and all(v >= 97 or v < 65 for v in y), bool(y) and all(v < 97 for v in y), same and [v & 15 for v in sx] == [v & 15 for v in sy], bool(y) and len({v & 1 for v in y}) == 1, len(dy) > 0 and 0 in dy, set(y) <= set(x))
def num_props(x, y):
    a, b = x, y; return (a == b, b > a, b >= 0, b in (0, 1), (a ^ b) & 1 == 0, b & a == b, b | a == b, a != 0 and b % a == 0, abs(b - a) <= 2, abs(b) > 4 * abs(a) + 8, abs(b) < abs(a), b & 1 == 0, b & (b - 1) == 0, b & (a ^ b) == 0, (b + a) & 255 in (0, 255), b.bit_length() == a.bit_length())
def signature(dom, ex):
    f = vec_props if TAB[dom.name].vec or dom.primary_type == 'B' else num_props; r = [f(x[0], y) for x, y in ex]; s = [(sum(c) == len(r)) * 2 + (sum(c) == 0) * 1 for c in zip(*r)]
    if len(ex[0][0]) > 1: q = [f(x[1], y) for x, y in ex]; s += [(sum(c) == len(q)) * 2 + (sum(c) == 0) * 1 for c in zip(*q)]
    return s                                   # each entry: 2 always true, 1 always false, 0 mixed
class SelfGuide:
    def __init__(s, dom, vals, rng, n, nargs=1, depths=(1, 2, 3, 4, 5, 6), fresh=True):
        s.dom = dom; m = TAB[dom.name].map; s.ops = [o for o in dom.ops()]; prim = [o for o in s.ops if o.ret_type == dom.primary_type]; con = collections.defaultdict(list); s.cost = 0; s.n = 0
        for t, v, r in dom.constants(): con[t].append(('const', v, r))
        s.pos = collections.defaultdict(lambda: collections.Counter()); s.tot = collections.Counter(); s.all = collections.Counter(); tries = 0
        while s.n < n and tries < 4 * n:
            tries += 1; a = ('var', 0)
            for _ in range(rng.choice(depths)):
                o = rng.choice(prim); sl = [i for i, t in enumerate(o.arg_types) if t == dom.primary_type]; k = rng.choice(sl); args = []
                for i, t in enumerate(o.arg_types): args.append(a if i == k else ('var', rng.randrange(nargs)) if t == dom.primary_type and rng.random() < .5 else rng.choice(con[t]))
                a = ('app', o.name, *args)
            ex = []; ok = True
            for _ in range(6):
                e = tuple(rng.choice(vals) for _ in range(nargs)); y, c = V6.eval_ast(a, e, m, dom)
                if y is None: ok = False; break
                ex.append((e, y))
            s.cost += V6.ast_size(a)           # one operation per operator over the example vector, as in the search
            if not ok or len({repr(y) for _, y in ex}) < 2: continue
            g = signature(dom, ex); s.cost += len(g); s.learn(a, g); s.n += 1
    def learn(s, a, g, w=1):
        u = set(V6.extract_ast_ops(a)); s.all['n'] += w
        for i, v in enumerate(g): s.all[i, v] += w
        for o in u:
            s.tot[o] += w
            for i, v in enumerate(g): s.pos[o][i, v] += w
    def scores(s, g):
        r = {}
        for o in s.ops:
            p, N = s.tot[o.name], s.all['n']; q = N - p; l = math.log((p + 1) / (q + 1))
            for i, v in enumerate(g): l += .5 * math.log((s.pos[o.name][i, v] + .5) / (p + 1.5) / ((s.all[i, v] - s.pos[o.name][i, v] + .5) / (q + 1.5)))   # half weight: the properties overlap
            r[o.name] = l
        return r
def plan(sc, t1, t2):
    """Cheap, normal or late, relative to the best-scoring operators."""
    m = sorted(sc.values(), reverse=True)[:3]; m = sum(m) / len(m); return sorted(sc, key=lambda o: -sc[o]), {o: 1 if v >= m - t1 else 2 if v >= m - t2 else 3 for o, v in sc.items()}
