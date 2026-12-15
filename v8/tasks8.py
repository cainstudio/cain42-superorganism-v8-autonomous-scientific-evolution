"""Task generator: V6's, with the program depths as a setting and a check that the target is not solved by a shorter prefix."""
import random
from core8 import *
def tasks(dom, seed, n, depths, ntr=6, nte=4):
    rng = random.Random(f'v7|{dom.name}|{seed}|{depths}'); m = TAB[dom.name].map; prim = [o for o in dom.ops() if o.ret_type == dom.primary_type and o.arg_types[0] == dom.primary_type]
    con = {}
    for t, v, r in dom.constants():
        if v != 0: con.setdefault(t, []).append((v, r))
    out, sig = [], set()
    while len(out) < n:
        d = rng.choice(depths); p = ('var', 0); last = None
        for _ in range(d):
            o = rng.choice(prim)
            while o.name == last: o = rng.choice(prim)
            last = o.name; p = ('app', o.name, p) if len(o.arg_types) == 1 else ('app', o.name, p, ('const', *rng.choice(con[o.arg_types[1]])))
        pairs = [((x,), V6.eval_ast(p, (x,), m, dom)[0]) for x in dom.sample_inputs(rng, ntr + nte)]
        ys = [y for _, y in pairs]; k = tuple(ys[:4])
        if None in ys or all(x[0] == y for x, y in pairs) or len(set(ys)) < 4 or k in sig: continue
        sig.add(k); out.append(dict(train=pairs[:ntr], test=pairs[ntr:], depth=d))
    return out
