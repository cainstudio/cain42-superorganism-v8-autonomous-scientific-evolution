"""Recomputes every primary test from the raw rows with separate code and a different method, then compares with the frozen analysis.
p-values: the product of (x^d + x^-d) is held in one large integer, and its coefficients count the sign patterns.
Usage: second_stats.py <results folder> <results.json>"""
import sys, json, os
from fractions import Fraction
D, ref = sys.argv[1], json.load(open(sys.argv[2])); load = lambda f: [json.loads(l) for l in open(os.path.join(D, f))]
def p_two_sided(d):
    n, t, w = len(d), sum(map(abs, d)), len(d) + 1; P = 1                      # each coefficient gets n+1 bits, enough for 2^n
    for v in d: P *= 1 + (1 << (2 * abs(v) * w))                               # exponent shifted by |v| so it is never negative
    m = (1 << w) - 1; o = abs(sum(d)); hit = sum(P >> (k * w) & m for k in range(2 * t + 1) if abs(k - t) >= o); return Fraction(hit, 2 ** n)
def adjust(ps): return [min(Fraction(1), max((len(ps) - sum(q < r or (q == r and j < i) for j, q in enumerate(ps))) * r for i, r in enumerate(ps) if r <= p)) for p in ps]
bad = tests = 0
def family(name, rows):
    """rows: (id, integer differences, number of tasks behind one difference, bar)"""
    global bad, tests
    ps = [p_two_sided(d) for _, d, _, _ in rows]; R = {t['id']: t for t in ref[name]['primary']}
    for (i, d, n, bar), p, h in zip(rows, ps, adjust(ps)):
        t = R[i]; eff = sum(d) / len(d) / n; v = 'SUPPORTED' if h < .05 and eff >= bar and t['ci95'][0] > 0 else 'NOT SUPPORTED'
        ok = abs(eff - t['diff']) < 6e-5 and abs(float(p) - t['p']) <= 1e-9 * max(1e-12, t['p']) + 1e-15 and abs(float(h) - t['p_holm']) <= 1e-9 and v == t['verdict']; tests += 1; bad += not ok; print('same' if ok else 'DIFFERENT', name, i, f'{eff:+.4f} p={float(p):.3g} Holm={float(h):.3g} {v}')
def paired(rows, keys, a, b):
    M = {}
    for r in rows: M.setdefault(tuple(r[k] for k in keys), {})[r['arm']] = r['solved']
    return [m[a] - m[b] for _, m in sorted(M.items())]
if 'GUIDE-8' in ref: r = load('guide8.jsonl'); family('GUIDE-8', [(i, paired(r, ('domain', 'seed'), 'GUIDED', b), 24, bar) for i, b, bar in (('G1', 'HAND_AUTHOR', .03), ('G2', 'V6_G2', .05), ('G3', 'GUIDED_SHUFFLED', .03), ('G4', 'AUTHOR', .03))])
if 'CHAMPION-8' in ref: family('CHAMPION-8', [('C1', paired(load('champion8.jsonl'), ('domain', 'seed'), 'CHAMPION', 'GUIDED'), 24, .02)])
if 'RECUR-8' in ref:
    r = load('recur8.jsonl'); f = lambda a, b, ds=(0, 1, 2): [sum(sum(q['test'][a][x]) - sum(q['test'][b][x]) for x in ds) for q in r]
    family('RECUR-8', [(i, f('G5', b), 720, bar) for i, b, bar in (('R1', 'NONREC_G5', .02), ('R2', 'FIXED_IMPROVER_G5', .02), ('R3', 'RANDOM_G5', .02), ('R4', 'G0', .05), ('R5', 'GUIDED', .02))] + [('R6', f('G6_TRANSFERRED_IMPROVER', 'G6_UNTRAINED_IMPROVER', (2,)), 240, .02)])
if 'EXTERNAL-8' in ref:
    r = load('external8.jsonl'); family('EXTERNAL-8', [(i, paired([q for q in r if q['family'] == fam], ('seed',), 'GUIDED', 'HAND_AUTHOR'), next(q['n'] for q in r if q['family'] == fam), .02) for i, fam in (('X2', 'hackers_delight'), ('X1', 'oeis_core'))])
print(f'{tests - bad} of {tests} primary tests agree'); sys.exit(bad > 0)
