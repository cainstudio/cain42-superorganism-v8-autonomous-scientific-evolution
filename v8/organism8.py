"""V8: a solving stream under one fixed operation budget, and an improver that learns from its own trial log.
Everything is charged to the same budget: probing, laws, inverse search, validation, macros, profiling, solving."""
import random, collections, math
from core8 import *
from tasks8 import tasks
import guide8
from guide8 import SelfGuide, signature, plan
GENES = dict(share=[0, 150, 300, 450, 600, 750], depth=[1, 2, 3, 4], aux=[1, 2, 3], goalcap=[96, 384, 1500], max_cost=[4, 5, 6, 7, 8], laws=[0, 1], macros=[0, 3, 8],
             r1=[0, 100, 200, 380, 800], r2=[0, 100, 200, 380, 800], order=[0, 1], rare=[0, 1], regrank=[0, 1], cap=[10, 15, 20, 30], dreams=[0, 100, 300, 800], t1=[1, 2, 3, 5], t2=[3, 5, 8, 12], own=[0, 1, 4])
V6_G2 = dict(share=450, depth=2, aux=2, goalcap=384, max_cost=5, laws=1, macros=0, r1=380, r2=380, order=0, rare=0, regrank=0, cap=10, dreams=0, t1=2, t2=5, own=0)
AUTHOR = dict(V6_G2, depth=3, goalcap=1500, max_cost=8, r1=200, r2=200, cap=15)      # chosen by hand on development tasks
GUIDED = dict(AUTHOR, dreams=300, t1=2, t2=5)
PLAIN = dict(V6_G2, r1=0, r2=0, laws=0, share=0)
def discover(dom, vals, rng, led, regs, laws, have, budget, stage):
    """V6's discover_single_inverses with the C search (same random draws, same charges)."""
    keep = V6.solve_v6
    def fast(d, ex, at, regs=(), laws=None, budget=0, max_cost=4):
        s, i, _ = solve(prep(d, list(regs), laws), ex, at, budget, max_cost); return s, i
    V6.solve_v6 = fast
    try: return V6.discover_single_inverses(dom, vals, rng, led, regs, laws, have, budget_per_slot=budget, stage=stage)[0]
    finally: V6.solve_v6 = keep
_G = {}
def make_guide(dom, vals, seed, n, nargs, ablate=None):
    k = (dom.name, seed, n, nargs, ablate, repr(vals)); import copy
    if k not in _G:
        if len(_G) > 64: _G.clear()
        g = SelfGuide(dom, vals, random.Random(f'dream|{seed}'), n, nargs)
        if ablate == 'shuffled':      # same guide, but what it learned about each operator is handed to another operator
            q = random.Random(f'shuffle|{seed}'); names = [o.name for o in g.ops]; m = names[:]; q.shuffle(m); g.pos = collections.defaultdict(collections.Counter, {a: g.pos[b] for a, b in zip(names, m)}); g.tot = collections.Counter({a: g.tot[b] for a, b in zip(names, m)})
        _G[k] = g
    return copy.deepcopy(_G[k])
def commutative(dom, vals, rng, led, laws):
    """V6 reserves a place for commutativity laws but never looks for any. This looks for them."""
    for o in dom.ops():
        if len(o.arg_types) == 2 and o.arg_types[0] == o.arg_types[1]:
            ok = True
            for _ in range(24):
                a, b = rng.choice(vals), dom.sample_aux(o.arg_types[1], None, rng, adversarial=rng.random() < .4); x, y = V6._eval_combiner(o, 0, a, b, dom), V6._eval_combiner(o, 0, b, a, dom); led.law_discovery_ops += 2
                if x != y: ok = False; break
            if ok: laws.commutatives.add(o.name)
def correct(dom, sol, tests): return sol is not None and all(dom.eq(V6.eval_ast(sol, x, TAB[dom.name].map, dom)[0], y) for x, y in tests)
def stream(dom, tasks, th, seed, unit=1800, mode='v7', supplied=None, warm=None, ablate=None):
    """Solves tasks in order. mode 'v6g3' reproduces V6's G3 (separate profiling tasks in warm, hard pruning); 'v6gov' adds its rollback check."""
    total = unit * len(tasks); rng = random.Random(seed * 13 + 7); led = V6Ledger(); at = lambda t: (dom.primary_type,) * len(t['train'][0][0])
    vals = [x[0] for t in (warm or tasks)[:10] for x, _ in t['train']]; regs, laws, order, costs = [], None, None, None; n1 = n2 = used = 0
    if supplied is not None: regs = list(supplied)
    elif th['r1']:
        have = set(); regs = discover(dom, vals, rng, led, [], None, have, th['r1'], 'R1'); n1 = len(regs)
        if th['laws']:
            laws = V6.discover_algebraic_laws(dom, vals, rng, led)
            if th['laws'] == 2: commutative(dom, vals, rng, led, laws)
        if th['r2']: r = discover(dom, vals, rng, led, regs, laws, have, th['r2'], 'R2'); n2 = len(r); used = sum(x['used_reg_in_synthesis'] for x in r); regs = regs + r
    if laws is None and th['laws']:
        laws = V6.discover_algebraic_laws(dom, vals, rng, led)
        if th['laws'] == 2: commutative(dom, vals, rng, led, laws)
    kw = dict(max_cost=th['max_cost'], share=th['share'], depth=th['depth'], aux=th['aux'], goalcap=th['goalcap'])
    if mode.startswith('v6g'):
        ops = collections.Counter(); pairs = collections.Counter(); hits = collections.Counter(); cost = collections.Counter(); P = prep(dom, regs, laws)
        for t in warm[:8]:
            s, i, u = solve(P, t['train'], at(t), 850, **kw); led.g3_profile_ops += i['ops']
            for j, g in enumerate(regs): cost[g['id']] += u[2 * j]; hits[g['id']] += u[2 * j + 1]
            if s: ops.update(V6.extract_ast_ops(s)); pairs.update(V6.extract_ast_pairs(s))
        mac = V6.synthesize_compositional_macros(dom, regs, vals, rng, led, max_macros=3, preferred_pairs=[p for p, _ in pairs.most_common(6)]); yk = lambda r: ((hits[r['id']] + .1) / (cost[r['id']] + 10.), hits[r['id']])
        g3 = sorted([r for r in regs if hits[r['id']] or r['vtype'] is None or r['round'] == 'R2'] or regs, key=yk, reverse=True) + mac; o3 = [o for o, _ in ops.most_common()] or None
        if mode == 'v6gov':
            res = []
            for rr, oo in ((regs, None), (g3, o3)):
                k = c = 0
                for t in warm[10:16]: s, i, _ = solve(prep(dom, rr, laws, oo), t['train'], at(t), 950, **kw); c += i['ops']; k += correct(dom, s, t['test'])
                led.g3_diag_ops += c; res.append((k, -c))
            if res[1] > res[0]: regs, order = g3, o3
        else: regs, order = g3, o3
    G, GS = None, {}      # one guide per number of inputs, built and charged when first needed
    spent = disc = led.total_discovery_ops; solved = fp = found = 0; ops = collections.Counter(); pairs = collections.Counter(); hits = collections.Counter(); macro = False; P = prep(dom, regs, laws, order); per = []
    for i, t in enumerate(tasks):
        if th['macros'] and not macro and found >= 6 and regs:
            b = led.macro_ops; regs = regs + V6.synthesize_compositional_macros(dom, regs, vals, rng, led, max_macros=th['macros'], preferred_pairs=[p for p, _ in pairs.most_common(8)]); spent += led.macro_ops - b; disc += led.macro_ops - b; macro = True; P = prep(dom, regs, laws, order, costs)
        left = total - spent; bud = min(left, int(left / (len(tasks) - i) * th['cap'] / 10))
        if bud <= 0: per.append(0); continue
        if th['dreams']:
            k = len(at(t))
            if k not in GS: GS[k] = make_guide(dom, vals, seed, th['dreams'], k, ablate); spent += GS[k].cost; disc += GS[k].cost
            G = GS[k]; g = signature(dom, t['train']); spent += len(g); sc = G.scores([0] * len(g) if ablate == 'no_properties' else g); o8, c8 = plan(sc, th['t1'], th['t2']); P = prep(dom, sorted(regs, key=lambda r: -(sc[r['h_name']] if 'h_name' in r else min(sc[r['inner_h']], sc[r['outer_h']]))) if ablate != 'no_inverse_order' else regs, laws, o8, None if ablate == 'order_only' else c8); bud = max(0, min(bud, total - spent))
        s, inf, u = solve(P, t['train'], at(t), bud, **kw); spent += inf['ops']; ok = correct(dom, s, t['test']); solved += ok; fp += s is not None and not ok; per.append(int(ok))
        if s is not None:      # learning uses only programs that fit the visible examples
            found += 1; ops.update(V6.extract_ast_ops(s)); pairs.update(V6.extract_ast_pairs(s)); hits.update(inf['used_regs'])
            if G is not None and th['own']: G.learn(s, g, th['own'])       # learns from its own programs, never from hidden examples
            if G is None and found >= 3 and (th['order'] or th['rare'] or th['regrank']):
                if th['order']: order = [o for o, _ in ops.most_common()]
                if th['rare']: costs = {o.name: 2 for o in dom.ops() if not ops[o.name]} if found >= 6 else None
                if th['regrank']: regs = sorted(regs, key=lambda r: -hits[r['id']])
                P = prep(dom, regs, laws, order, costs)
    return dict(solved=solved, false_positives=fp, n=len(tasks), spent=spent, budget=total, discovery=disc, n_r1=n1, n_r2=n2, r2_used_inherited=used, per_task=per)
DEV = ('string_cipher_dev', 'bitvector_algebra_dev')
UNIT, DEPTHS = 5400, (4, 5, 6)
def fitness(th, seed, n=16, doms=DEV):
    """One evaluation: solved tasks over the development domains, on tasks fixed by the seed."""
    s = o = 0
    for d in doms: r = stream(DOMAINS[d], tasks(DOMAINS[d], seed, n, DEPTHS), th, seed, unit=UNIT); s += r['solved']; o += r['spent']
    return s, o
KEYS = [(g, v) for g, vs in GENES.items() for v in vs]; IX = {k: i for i, k in enumerate(KEYS)}
def mutate(th, rng):
    c = dict(th)
    for g in rng.sample(list(GENES), rng.choice((1, 1, 2, 3))): c[g] = rng.choice([v for v in GENES[g] if v != th[g]])
    return c
def fit(log, ridge):
    """Ridge regression of score change on what the edit changed. log: (parent, child, change)."""
    n = len(KEYS); A = [[ridge * (i == j) for j in range(n)] + [0.] for i in range(n)]
    for p, c, d in log:
        x = [(IX[(g, c[g])], 1.) for g in GENES if c[g] != p[g]] + [(IX[(g, p[g])], -1.) for g in GENES if c[g] != p[g]]
        for i, a in x:
            for j, b in x: A[i][j] += a * b
            A[i][n] += a * d
    for i in range(n):
        q = A[i][i]
        for j in range(i, n + 1): A[i][j] /= q
        for k in range(n):
            f = A[k][i]
            if k != i and f:
                for j in range(i, n + 1): A[k][j] -= f * A[i][j]
    return [A[i][n] for i in range(n)]
def predict(w, p, c): return sum(w[IX[(g, c[g])]] - w[IX[(g, p[g])]] for g in GENES if c[g] != p[g])
def propose(th, w, temp, rng, k=24):
    if w is None: return mutate(th, rng)
    cs = [mutate(th, rng) for _ in range(k)]; s = [predict(w, th, c) / temp for c in cs]; m = max(s); return rng.choices(cs, [math.exp(x - m) for x in s])[0]
SETTINGS = [(r, t) for r in (1., 4., 16.) for t in (.1, .3, 1.)]
def tune(log, start):
    """G5 step: choose the learning settings that best predicted the later part of the improver's own log."""
    best = None
    for r, t in SETTINGS:
        w = fit(log[:start], r); pr = [predict(w, p, c) / t for p, c, _ in log[start:]]; d = [x[2] for x in log[start:]]
        m = max(pr); e = [math.exp(x - m) for x in pr]; v = sum(a * b for a, b in zip(e, d)) / sum(e)        # expected change if proposals had been drawn with these settings
        if best is None or v > best[0]: best = (v, r, t)
    return best[1:]
def phase(th, w, temp, rng, seeds, log, evals, kind='edit', doms=DEV, n=16):
    """Runs a fixed number of paired evaluations. A change needs a win on fresh tasks, then a second fresh check without loss."""
    used = ops = acc = 0
    while used < evals:
        c = {g: rng.choice(v) for g, v in GENES.items()} if kind == 'random' else propose(th, w, temp, rng)
        s = next(seeds); a, o1 = fitness(th, s, n, doms); b, o2 = fitness(c, s, n, doms); used += 1; ops += o1 + o2; d = b - a; log.append((dict(th), c, d))
        if d > 0 and used < evals:
            s = next(seeds); a, o1 = fitness(th, s, n, doms); b, o2 = fitness(c, s, n, doms); used += 1; ops += o1 + o2; log.append((dict(th), c, b - a))
            if b >= a and (b - a) + d >= 2: th = c; acc += 1
    return th, ops, acc
