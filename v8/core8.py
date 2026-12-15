"""V8 core. V6's probing, validation and law code is imported unmodified from vendor/; the search runs in engine8.c."""
import os, sys, ctypes as C, random, collections
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/vendor')
import v6_discovery_core as V6
from v6_domains import StringCipherDSL, BitvectorAlgebraDSL, generate_domain_tasks
sys.modules['v7_discovery_core'] = V6      # V7's domain file only needs the shared base classes
from v7_domains_src import GraphStateDSL
from v6_discovery_core import OpSpec, DomainDSL, V6Ledger
L = C.CDLL(os.environ.get('ENGINE8', D + '/libengine8.so'))
class Val(C.Structure): _fields_ = [('a', C.c_int64), ('n', C.c_uint8), ('d', C.c_uint8 * 31)]
class Op(C.Structure): _fields_ = [(k, C.c_int32) for k in ('id', 'ar', 't0', 't1', 'ret', 'cost')]
class Reg(C.Structure): _fields_ = [(k, C.c_int32) for k in ('macro', 'h', 'slot', 'vt', 'sz', 'n', 'h2', 'vt2', 'sz2', 'n2')] + [('code', C.c_int16 * 16), ('code2', C.c_int16 * 16)]
class Cfg(C.Structure): _fields_ = [(k, C.c_int32) for k in ('budget', 'max_cost', 'share', 'depth', 'aux', 'goalcap', 'primary', 'nex', 'nargs', 'nconst', 'nop', 'nreg')]
IDS = {n: i for base, names in ((0, 'rev swapcase rotl1 rotr1 shift1 unshift1 rotl_k rotr_k caesar prepend append twist wrap_rev enc_swap upper drop_first drop_last dedup_adj neg_i'),
    (32, 'bnot brev bswap_nib brotl1 brotr1 bneg bxor badd bsub brotl_k brotr_k baffine bscramble bnib_add band bor bshr1 bclamp kneg'),
    (64, 'zinc zdec zneg zdbl zhalf zsq zadd zsub zmul zdiv zmod zpow2 zfact zisqrt'), (96, 'wnot wneg winc wdec wand wor wxor wadd wsub wshr washr wshl wult')) for i, n in enumerate(names.split(), base)}
IDS.update({n: i for i, n in enumerate('swap_01 swap_23 inc_all dec_all invert_mod add_k sub_k phase_shift edge_add diffuse_max zero_node0 clamp7'.split(), 109)}, cycle_l=2, cycle_r=3, flip_ends=0, rot_k=6, unrot_k=7, twist_graph=11, xor_k=38, mask_k=46)
M32 = 0xFFFFFFFF; ZL = 10**15
def _fact(a):
    if not 0 <= a <= 17: return None
    r = 1
    for i in range(2, a + 1): r *= i
    return r
def _isq(a):
    import math
    return math.isqrt(a) if a >= 0 else None
class _Scalar(DomainDSL):
    def perturb(self, v, mode, rng): return self.fix([v + 1, v - 1, -v if v else 1, v + 2, v ^ 1, v + 17][mode])
class IntegerDSL(_Scalar):
    """Integer functions: the usual arithmetic operations. Written and frozen before any OEIS term was read."""
    name, primary_type = 'integer', 'Z'
    fix = staticmethod(lambda v: v)
    def ops(self):
        u = lambda n, f: OpSpec(n, ('Z',), 'Z', f); b = lambda n, f: OpSpec(n, ('Z', 'Z'), 'Z', f)
        return [u('zinc', lambda a: a + 1), u('zdec', lambda a: a - 1), u('zneg', lambda a: -a), u('zdbl', lambda a: 2 * a), u('zhalf', lambda a: a // 2), u('zsq', lambda a: a * a),
                b('zadd', lambda a, c: a + c), b('zsub', lambda a, c: a - c), b('zmul', lambda a, c: a * c), b('zdiv', lambda a, c: a // c if c else None), b('zmod', lambda a, c: a % c if c else None),
                u('zpow2', lambda a: 1 << a if 0 <= a <= 49 else None), u('zfact', _fact), u('zisqrt', _isq)]
    def constants(self): return [('Z', k, str(k)) for k in (0, 1, 2, 3)]
    def sample_inputs(self, rng, n): return [rng.randint(0, 12) for _ in range(n)]
    def adversarial_inputs(self): return [0, 1, 2, 3, 5, 7, 10, 16, 31, 64, 100, -1, -2, -7, -10, 9, 12, 255]
    def sample_aux(self, t, p, rng, adversarial=False): return rng.choice([1, 2, 3, 7, -1, -3] if adversarial else [1, 2, 3, 4, 5, 8])
    def valid_val(self, v): return v is not None and -ZL <= v <= ZL
    def handwritten_inverses(self): return _hand([('zinc', 'zdec'), ('zdec', 'zinc'), ('zneg', 'zneg'), ('zdbl', 'zhalf'), ('zsq', 'zisqrt')], [('zadd', 0, 'zsub'), ('zadd', 1, 'zsub'), ('zsub', 0, 'zadd'), ('zmul', 0, 'zdiv'), ('zmul', 1, 'zdiv')], 'Z')
class WordDSL(_Scalar):
    """32-bit words with the basic operations used in Hacker's Delight."""
    name, primary_type = 'word32', 'W'
    fix = staticmethod(lambda v: v & M32)
    def ops(self):
        u = lambda n, f: OpSpec(n, ('W',), 'W', f); b = lambda n, f, t='W': OpSpec(n, ('W', t), 'W', f); s = lambda a: a - (1 << 32) if a >> 31 else a
        return [u('wnot', lambda a: a ^ M32), u('wneg', lambda a: -a & M32), u('winc', lambda a: (a + 1) & M32), u('wdec', lambda a: (a - 1) & M32),
                b('wand', lambda a, c: a & c), b('wor', lambda a, c: a | c), b('wxor', lambda a, c: a ^ c), b('wadd', lambda a, c: (a + c) & M32), b('wsub', lambda a, c: (a - c) & M32),
                b('wshr', lambda a, k: a >> k, 'K'), b('washr', lambda a, k: (s(a) >> k) & M32, 'K'), b('wshl', lambda a, k: (a << k) & M32, 'K'), b('wult', lambda a, c: int(a < c))]
    def constants(self): return [('W', 0, '0'), ('W', 1, '1'), ('W', M32, '-1')] + [('K', k, str(k)) for k in (1, 2, 4, 8, 16, 31)]
    def sample_inputs(self, rng, n): return [rng.getrandbits(32) if rng.random() < .6 else rng.getrandbits(rng.choice((4, 8, 16))) for _ in range(n)]
    def adversarial_inputs(self): return [0, 1, 2, 3, 7, 8, 255, 256, 65535, 65536, 2**31, 2**31 - 1, M32, M32 - 1, 0x55555555, 0xAAAAAAAA, 0xF0F0F0F0, 12345678]
    def sample_aux(self, t, p, rng, adversarial=False):
        if t == 'K': return rng.choice([1, 2, 4, 8, 16, 31])
        return rng.choice([0, 1, M32, 2**31]) if adversarial else rng.getrandbits(32)
    def valid_val(self, v): return v is not None and 0 <= v <= M32
    def handwritten_inverses(self): return _hand([('wnot', 'wnot'), ('wneg', 'wneg'), ('winc', 'wdec'), ('wdec', 'winc')], [('wxor', 0, 'wxor'), ('wxor', 1, 'wxor'), ('wadd', 0, 'wsub'), ('wadd', 1, 'wsub'), ('wsub', 0, 'wadd')], 'W')
def _hand(un, bi, t):
    return [dict(id=f'hand:{h}:0', kind='single', h_name=h, slot=0, vtype=None, inv_ast=('app', g, ('var', 0))) for h, g in un] + [dict(id=f'hand:{h}:{s}', kind='single', h_name=h, slot=s, vtype=t, inv_ast=('app', g, ('var', 0), ('var', 1))) for h, s, g in bi]
DOMAINS = {d.name: d for d in (StringCipherDSL(), BitvectorAlgebraDSL(), IntegerDSL(), WordDSL(), GraphStateDSL())}

class Tables:
    """Static C tables for one domain."""
    def __init__(s, dom):
        s.dom, s.ops = dom, dom.ops(); s.map = {o.name: o for o in s.ops}; s.T = {dom.primary_type: 0}
        for o in s.ops:
            for t in o.arg_types: s.T.setdefault(t, len(s.T))
        s.names = {IDS[o.name]: o.name for o in s.ops}; s.consts = dom.constants(); s.str = dom.primary_type == 'S'; s.vec = dom.primary_type in 'SBG'
        s.ct = (C.c_int32 * 16)(*[s.T[t] for t, _, _ in s.consts]); s.cv = (C.c_int64 * 16)(*[ord(v) if isinstance(v, str) else v for _, v, _ in s.consts]); s.cache = {}
    def val(s, x):
        v = Val()
        if isinstance(x, int): v.a = x
        elif isinstance(x, str) and s.str is False: v.a = ord(x)
        else:
            b = x.encode('latin1') if isinstance(x, str) else bytes(x); v.n = len(b)
            for i, c in enumerate(b): v.d[i] = c
        return v
    def aux(s, x): return Val(a=ord(x) if isinstance(x, str) else x)
    def code(s, ast):
        if ast[0] == 'var': return [ast[1]]
        if ast[0] == 'const': return [1000 + next(i for i, (t, v, r) in enumerate(s.consts) if v == ast[1] and r == ast[2])]
        o = []
        for c in ast[2:]: o += s.code(c)
        return o + [(2000 if len(ast) == 3 else 3000) + IDS[ast[1]]]
    def reg(s, r):
        g = Reg(); ty = lambda t: -1 if t is None else s.T[t]
        if r.get('kind') == 'macro2':
            g.macro = 1; a, b = s.code(r['inv1_ast']), s.code(r['inv2_ast']); g.h, g.h2, g.vt, g.vt2 = IDS[r['inner_h']], IDS[r['outer_h']], ty(r['vtype1']), ty(r['vtype2'])
            g.sz, g.sz2, g.n, g.n2 = max(1, V6.ast_size(r['inv1_ast'])), max(1, V6.ast_size(r['inv2_ast'])), len(a), len(b); g.code[:len(a)] = a; g.code2[:len(b)] = b
        else: a = s.code(r['inv_ast']); g.h, g.slot, g.vt, g.sz, g.n = IDS[r['h_name']], r['slot'], ty(r['vtype']), max(1, V6.ast_size(r['inv_ast'])), len(a); g.code[:len(a)] = a
        return g
    def laws(s, lw):
        U, B, K, I = (C.c_uint8 * 16384)(), (C.c_uint8 * 16384)(), (C.c_uint8 * 128)(), (C.c_int8 * 4096)()
        if lw is not None:
            for f in lw.involutions | lw.idempotents: U[IDS[f] * 128 + IDS[f]] = 1
            for g, f in lw.unary_cancellations: U[IDS[g] * 128 + IDS[f]] = 1
            for g, f in lw.binary_cancellations: B[IDS[g] * 128 + IDS[f]] = 1
            for f, c in lw.identities:
                for i, (t, v, _) in enumerate(s.consts):
                    if v == c and t == s.map[f].arg_types[1]: I[IDS[f] * 32 + i] = 1
            for f in lw.commutatives: K[IDS[f]] = 1
        return U, B, K, I
    def ast(s, code):
        st = []; i = 0
        while i < len(code):
            t = code[i]; i += 1
            if t < 10: st.append(('var', t))
            elif t == 1000:
                st.append(('const', code[i])); i += 1
            elif t < 3000: st[-1] = ('app', s.names[t - 2000], st[-1])
            elif t < 4000: b = st.pop(); st[-1] = ('app', s.names[t - 3000], st[-1], b)
            else: b = st.pop(); st[-1] = ('app', s.names[t - 4000], b, st[-1])
        return s.typed(st[0])
    def typed(s, a, t=None):
        t = t or s.dom.primary_type
        if a[0] == 'var': return a
        if a[0] == 'const': return next(('const', v, r) for ty, v, r in s.consts if ty == t and ((ord(v) if isinstance(v, str) else v) - a[1]) % 2**32 == 0)
        return ('app', a[1]) + tuple(s.typed(c, u) for c, u in zip(a[2:], s.map[a[1]].arg_types))
TAB = {n: Tables(d) for n, d in DOMAINS.items()}
def prep(dom, regs, laws, order=None, costs=None):
    """Packs regressions, laws and operator order once for many solves."""
    T = TAB[dom.name]; rank = {n: i for i, n in enumerate(order or [])}; ops = sorted(T.ops, key=lambda o: rank.get(o.name, 999)) if order else T.ops
    O = (Op * 32)(*[Op(IDS[o.name], len(o.arg_types), T.T[o.arg_types[0]], T.T[o.arg_types[1]] if len(o.arg_types) > 1 else 0, T.T[o.ret_type], (costs or {}).get(o.name, 1)) for o in ops])
    return T, O, (Reg * max(1, len(regs)))(*[T.reg(r) for r in regs]), T.laws(laws), list(regs), len(ops)
BUF = (C.c_int32 * 512)(); OUT = (C.c_int32 * 32)()
def solve(P, examples, arg_types, budget=1800, max_cost=5, share=450, depth=2, aux=2, goalcap=384):
    T, O, R, W, regs, nop = P; n = len(examples); k = len(arg_types); use = (C.c_int32 * (2 * max(1, len(regs))))()
    A = (Val * (n * k))(); Y = (Val * n)()
    for i, (x, y) in enumerate(examples):
        Y[i] = T.val(y)
        for j in range(k): A[j * n + i] = T.val(x[j]) if arg_types[j] == T.dom.primary_type else T.aux(x[j])
    types = (C.c_int32 * 4)(*[T.T[t] for t in arg_types]); c = Cfg(budget, max_cost, share, depth, aux, goalcap, 0, n, k, len(T.consts), nop, len(regs))
    m = L.solve(C.byref(c), A, Y, T.ct, T.cv, O, R, T.cv, *W, use, OUT, BUF, 512, types)
    return (T.ast(BUF[:m]) if m else None), dict(ops=OUT[0], pruned_by_laws=OUT[1], goals=OUT[2], pool=OUT[3], reg=bool(OUT[4]), used_regs=[regs[OUT[6 + i]]['id'] for i in range(OUT[5])]), use
