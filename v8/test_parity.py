"""engine8.c against V6's own solve_v6: same solution, same op count, same prune, pool and goal counts. Plus every operator against its Python definition."""
import random, sys, time
from core8 import *
from tasks8 import tasks as mktasks
bad = n = 0; t6 = t7 = 0; rng = random.Random(7)
def check(dom, ex, at, regs, laws, order, budget, mc):
    global bad, n, t6, t7
    a = time.time(); s6, i6 = V6.solve_v6(dom, ex, at, regs=regs, laws=laws, op_order=order, budget=budget, max_cost=mc); b = time.time()
    s7, i7, _ = solve(prep(dom, regs, laws, order), ex, at, budget, mc); c = time.time(); t6 += b - a; t7 += c - b; n += 1
    if s6 != s7 or any(i6[k] != i7[k] for k in ('ops', 'pruned_by_laws', 'pool', 'goals', 'used_regs')): bad += 1; bad < 4 and print(dom.name, len(regs), budget, s6, s7, i6, i7)
for name, seeds in (('string_cipher_dev', range(9001, 9013)), ('bitvector_algebra_dev', range(9001, 9013)), ('graph_state_dev', range(9001, 9009)), ('integer', range(9001, 9007)), ('word32', range(9001, 9007))):
    dom = DOMAINS[name]
    for sd in seeds:
        if name in ('integer', 'word32'):
            def mk():
                while True:
                    f = ('var', 0)
                    for _ in range(rng.choice((2, 3))): 
                        o = rng.choice([o for o in dom.ops() if o.name not in ('zfact', 'zpow2')]); f = ('app', o.name, f) if len(o.arg_types) == 1 else ('app', o.name, f, ('const', *rng.choice([(v, r) for t, v, r in dom.constants() if t == o.arg_types[1]])))
                    xs = [(x,) for x in dom.sample_inputs(rng, 6)]; ys = [V6.eval_ast(f, x, TAB[name].map, dom)[0] for x in xs]
                    if None not in ys: return dict(train=list(zip(xs, ys)))
            S = dict(train=[mk() for _ in range(6)], eval=[mk() for _ in range(6)])
        elif name == 'graph_state_dev': S = dict(train=mktasks(dom, sd, 6, (3, 4, 5)), eval=mktasks(dom, sd + 500, 6, (3, 4, 5)))
        else: S = generate_domain_tasks(dom, seed=sd, n_train=6, n_dev=1, n_eval=6)
        tv = [x[0] for t in S['train'] for x, _ in t['train']]; led = V6Ledger(); q = random.Random(sd)
        r1, _ = V6.discover_single_inverses(dom, tv, q, led, [], None, set(), budget_per_slot=380); laws = V6.discover_algebraic_laws(dom, tv, q, led)
        mac = V6.synthesize_compositional_macros(dom, r1, tv, q, led, max_macros=3); order = [o.name for o in dom.ops()][:]; q.shuffle(order)
        for tk in S['eval']:
            for regs, lw, od, bu in (([], None, None, 1800), (r1, None, None, 1800), (r1, laws, None, 900), (dom.handwritten_inverses() + mac, laws, order[:6], 1800)): check(dom, tk['train'], (dom.primary_type,), regs, lw, od, bu, 5)
        for o in dom.ops():      # inverse problems, which have a second input
            for sl, t in enumerate(o.arg_types):
                if t != dom.primary_type or o.ret_type != dom.primary_type: continue
                vt = None if len(o.arg_types) == 1 else o.arg_types[1 - sl]; ex = []
                for _ in range(120):
                    x = q.choice(tv); au = None if vt is None else dom.sample_aux(vt, x, q); y = V6._eval_combiner(o, sl, x, au, dom)
                    if y is not None and len(ex) < 8: ex.append(((y,) if vt is None else (y, au), x))
                if len(ex) >= 6: check(dom, ex, (dom.primary_type,) if vt is None else (dom.primary_type, vt), r1[:4], laws, None, 380, 4)
ob = on = 0
for name, dom in DOMAINS.items():      # every operator against its Python definition on random and boundary inputs
    T = TAB[name]
    for o in dom.ops():
        for _ in range(1500):
            a = []
            for t in o.arg_types: a.append(rng.choice(dom.adversarial_inputs()) if t == dom.primary_type and rng.random() < .4 else dom.sample_inputs(rng, 1)[0] if t == dom.primary_type else rng.choice([v for ty, v, _ in dom.constants() if ty == t] + ([-5, 7, -64, 64] if t == 'I' else [])))
            try: y = o.fn(*a)
            except Exception: y = None
            v = [T.val(x) if t == dom.primary_type else T.aux(x) for x, t in zip(a, o.arg_types)]; r = Val(); ok = L.ap(IDS[o.name], C.byref(v[0]), C.byref(v[1]) if len(v) > 1 else None, C.byref(r)); on += 1
            if not dom.valid_val(y): ob += bool(ok) and o.ret_type == dom.primary_type and T.vec is False and y is None; continue
            w = T.val(y) if o.ret_type == dom.primary_type else T.aux(y); ob += not ok or bytes(w) != bytes(r)
print(f'{on} operator calls compared, {ob} differ'); bad += ob
print(f'{n} searches compared, {bad} differ; V6 Python {t6:.1f}s, C {t7:.1f}s'); sys.exit(bad > 0)
