"""Scores saved programs with its own operator definitions. Imports nothing from the experiment.
Usage: rescore.py <programs.jsonl> <guide8.jsonl> [--json]"""
import sys, json
def rot(x, k): k = k % len(x) if x else 0; return x[k:] + x[:k]
def shift(s, k): return ''.join(chr((ord(c) - b + k) % 26 + b) if (b := 97 if 'a' <= c <= 'z' else 65 if 'A' <= c <= 'Z' else 0) else c for c in s)
nib = lambda v: (v % 16) * 16 + v // 16
def dedup(s): return ''.join(c for i, c in enumerate(s) if i == 0 or s[i - 1] != c)
cap = lambda r, s: r if len(s) < 20 else None
STR = dict(rev=lambda s: s[::-1], swapcase=str.swapcase, rotl1=lambda s: rot(s, 1), rotr1=lambda s: rot(s, -1), shift1=lambda s: shift(s, 1), unshift1=lambda s: shift(s, -1), rotl_k=rot, rotr_k=lambda s, k: rot(s, -k), caesar=shift, prepend=lambda s, c: cap(c + s, s), append=lambda s, c: cap(s + c, s), twist=lambda s, k: rot(s, k)[::-1],
    wrap_rev=lambda s, c: cap(s[::-1] + c, s), enc_swap=lambda s, k: shift(s.swapcase(), k), upper=str.upper, drop_first=lambda s: s[1:] if s else None, drop_last=lambda s: s[:-1] if s else None, dedup_adj=dedup, neg_i=lambda k: -k)
m = lambda f: lambda x, *k: [f(v, *k) for v in x]
BYT = dict(bnot=m(lambda v: v ^ 255), brev=lambda x: x[::-1], bswap_nib=m(nib), brotl1=lambda x: rot(x, 1), brotr1=lambda x: rot(x, -1), bneg=m(lambda v: (256 - v) % 256), bxor=m(lambda v, k: v ^ k % 256), badd=m(lambda v, k: (v + k) % 256), bsub=m(lambda v, k: (v - k) % 256), brotl_k=rot, brotr_k=lambda x, k: rot(x, -k), baffine=m(lambda v, k: (-1 - v - k) % 256),
    bscramble=lambda x, k: [v ^ k % 256 for v in reversed(x)], bnib_add=m(lambda v, k: nib((v + k) % 256)), band=m(lambda v, k: v & k % 256), bor=m(lambda v, k: v | k % 256), bshr1=m(lambda v: v // 2), bclamp=m(lambda v: 127 if v > 127 else v), kneg=lambda k: -k % 256)
sw = lambda x: [x[1], x[0]] + x[2:]
GRA = dict(cycle_l=lambda x: rot(x, 1), cycle_r=lambda x: rot(x, -1), flip_ends=lambda x: x[::-1], swap_01=sw, swap_23=lambda x: x[:2] + [x[3], x[2]] + x[4:], inc_all=m(lambda v: (v + 1) % 16), dec_all=m(lambda v: (v - 1) % 16), invert_mod=m(lambda v: v ^ 15), add_k=m(lambda v, k: (v + k) % 16), sub_k=m(lambda v, k: (v - k) % 16), xor_k=m(lambda v, k: v ^ k % 16), rot_k=rot, unrot_k=lambda x, k: rot(x, -k),
    twist_graph=lambda x, k: rot(x, k)[::-1], phase_shift=m(lambda v, k: (-1 - v - k) % 16), edge_add=lambda x, k: sw([(v + k) % 16 for v in x]), diffuse_max=lambda x: [max(a, b) for a, b in zip(x, rot(x, 1))], zero_node0=lambda x: [0] + x[1:], clamp7=m(lambda v: 7 if v > 7 else v), mask_k=m(lambda v, k: v & k % 16))
OPS = dict(string_cipher_dev=STR, bitvector_algebra_dev=BYT, graph_state_dev=GRA)
def run(p, a, F):
    if p[0] == 'var': return a[p[1]]
    if p[0] == 'const': return p[1]
    v = [run(q, a, F) for q in p[2:]]; return None if None in v else F[p[1]](*v)
def rescore(progs, ref):
    R = {(r['domain'], r['seed'], r['arm']): r for r in map(json.loads, open(ref))}; H = {}; n = rows = same = wrong_fit = 0
    for r in map(json.loads, open(progs)):
        k = (r['domain'], r['seed'])
        if 'hidden' in r: H[k] = r; continue
        F = OPS[r['domain']]; s = fp = 0
        for p, h, t in zip(r['programs'], H[k]['hidden'], H[k]['train']):
            n += 1
            if p is None: continue
            ok = all(run(p, a, F) == y for a, y in h); s += ok; fp += not ok; wrong_fit += not all(run(p, a, F) == y for a, y in t)
        q = R[k + (r['arm'],)]; rows += 1; same += (s, fp) == (q['solved'], q['false_positives'])
    return dict(tasks=n, rows=rows, rows_with_same_score=same, programs_that_do_not_fit_visible_examples=wrong_fit)
if __name__ == '__main__': print(json.dumps(rescore(sys.argv[1], sys.argv[2])))
