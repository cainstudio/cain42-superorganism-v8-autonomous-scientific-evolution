"""Frozen analysis for V8. Standard library only, no engine imports. Works on integer counts, so ties are exact.
Usage: analyze8.py <folder with guide8.jsonl recur8.jsonl champion8.jsonl external8.jsonl> <out.json>"""
import sys, json, random, collections, os
D = sys.argv[1]; J = lambda f: [json.loads(l) for l in open(f'{D}/{f}')] if os.path.exists(f'{D}/{f}') else []
def signflip(d):
    """Exact two-sided p: every sign pattern, counted over integer sums."""
    c = collections.Counter({0: 1})
    for x in d:
        n = collections.Counter()
        for s, k in c.items(): n[s + x] += k; n[s - x] += k
        c = n
    return sum(k for s, k in c.items() if abs(s) >= abs(sum(d))) / 2 ** len(d)
def holm(p):
    o = sorted(range(len(p)), key=lambda i: p[i]); r = [0] * len(p); m = 0
    for k, i in enumerate(o): m = max(m, min(1, (len(p) - k) * p[i])); r[i] = m
    return r
def con(d, n):
    q = random.Random(8); b = sorted(sum(q.choices(d, k=len(d))) / len(d) / n for _ in range(10000)); return dict(diff=round(sum(d) / len(d) / n, 4), ci95=[round(b[250], 4), round(b[9749], 4)], p=signflip(d), better_same_worse=[sum(x > 0 for x in d), sum(x == 0 for x in d), sum(x < 0 for x in d)])
def judge(T):
    for t, h in zip(T, holm([t['p'] for t in T])): t['p_holm'] = h; t['verdict'] = 'SUPPORTED' if h < .05 and t['diff'] >= t['bar'] and t['ci95'][0] > 0 else 'NOT SUPPORTED'
    return T
out = {}
def streams(rows, prim, pairs):
    M = {(r['domain'], r['seed'], r['arm']): r for r in rows}; assert len(M) == len(rows); K = sorted({k[:2] for k in M}); A = list(dict.fromkeys(r['arm'] for r in rows)); doms = list(dict.fromkeys(r['domain'] for r in rows)); assert len(M) == len(K) * len(A)
    f = lambda a, b, ds: con([M[k + (a,)]['solved'] - M[k + (b,)]['solved'] for k in K if k[0] in ds], 24)
    return dict(streams=len(K), evaluations=len(rows) * 24, over_budget=max(r['spent'] / r['budget'] for r in rows), arms={a: dict(all=round(sum(M[k + (a,)]['solved'] for k in K) / len(K) / 24, 4), **{d: round(sum(M[k + (a,)]['solved'] for k in K if k[0] == d) / sum(k[0] == d for k in K) / 24, 4) for d in doms}, false_positives=sum(M[k + (a,)]['false_positives'] for k in K), ops_per_task=round(sum(M[k + (a,)]['spent'] for k in K) / len(K) / 24)) for a in A},
                primary=judge([dict(id=i, test=f'{a} - {b}', bar=m, **f(a, b, doms)) for i, a, b, m in prim]), by_domain={f'{a} - {b}': {d: f(a, b, [d]) for d in doms} for _, a, b, _ in prim}, secondary={f'{a} - {b}': f(a, b, doms) for a, b in pairs})
G = J('guide8.jsonl')
if G: out['GUIDE-8'] = streams(G, [('G1', 'GUIDED', 'HAND_AUTHOR', .03), ('G2', 'GUIDED', 'V6_G2', .05), ('G3', 'GUIDED', 'GUIDED_SHUFFLED', .03), ('G4', 'GUIDED', 'AUTHOR', .03)], [('GUIDED', 'GUIDED_NO_PROPERTIES'), ('GUIDED', 'GUIDED_ORDER_ONLY'), ('GUIDED', 'GUIDED_NO_INVERSES'), ('GUIDED_OWN', 'GUIDED'), ('HAND_GUIDED', 'GUIDED'), ('HAND_GUIDED', 'HAND_AUTHOR'), ('GUIDED', 'HAND'), ('V6_G2', 'HAND'), ('AUTHOR', 'HAND_AUTHOR')])
C = J('champion8.jsonl')
if C: out['CHAMPION-8'] = streams(C, [('C1', 'CHAMPION', 'GUIDED', .02)], [('CHAMPION', 'V6_G2')])
R = J('recur8.jsonl')
if R:
    nt = len(R[0]['test']['G0'][0]); tot = lambda r, a, ds=(0, 1, 2): sum(sum(r['test'][a][d]) for d in ds)
    def rc(a, b, ds=(0, 1, 2)):
        x = con([tot(r, a, ds) - tot(r, b, ds) for r in R], 24 * nt * len(ds)); q = random.Random(9); B = []        # interval also resamples the shared test streams
        M = [[sum(r['test'][a][d][i] - r['test'][b][d][i] for d in ds) / 24 / len(ds) for i in range(nt)] for r in R]
        for _ in range(5000): c = q.choices(range(nt), k=nt); B.append(sum(sum(m[i] for i in c) for m in q.choices(M, k=len(M))) / len(M) / nt)
        B.sort(); x['ci95'] = [round(B[125], 4), round(B[4874], 4)]; return x
    S = dict(G5=('G3', 'G4', 'G5'), NONREC_G5=('G3', 'NONREC_G4', 'NONREC_G5'), FIXED_IMPROVER_G5=('G3', 'G4', 'FIXED_IMPROVER_G5'), RANDOM_G5=('RANDOM_G3', 'RANDOM_G4', 'RANDOM_G5')); ops = {a: round(sum(sum(r['ops'][k] for k in v) for r in R) / len(R)) for a, v in S.items()}
    out['RECUR-8'] = dict(lineages=len(R), search_ops=ops, search_ops_spread=round(max(ops.values()) / min(ops.values()) - 1, 3), arms={a: [round(sum(tot(r, a, (d,)) for r in R) / len(R) / 24 / nt, 4) for d in (0, 1, 2)] + [round(sum(tot(r, a) for r in R) / len(R) / 72 / nt, 4)] for a in R[0]['test']},
        primary=judge([dict(id=i, test=f'{a} - {b}', bar=m, **rc(a, b, ds)) for i, a, b, m, ds in [('R1', 'G5', 'NONREC_G5', .02, (0, 1, 2)), ('R2', 'G5', 'FIXED_IMPROVER_G5', .02, (0, 1, 2)), ('R3', 'G5', 'RANDOM_G5', .02, (0, 1, 2)), ('R4', 'G5', 'G0', .05, (0, 1, 2)), ('R5', 'G5', 'GUIDED', .02, (0, 1, 2)), ('R6', 'G6_TRANSFERRED_IMPROVER', 'G6_UNTRAINED_IMPROVER', .02, (2,))]]),
        steps={f'{a} - {b}': rc(a, b) for a, b in [('G3', 'G0'), ('G4', 'G3'), ('G5', 'G4'), ('G4', 'NONREC_G4'), ('G5', 'SCRAMBLED_G5'), ('G5', 'NO_INHERIT_G5'), ('NONREC_G5', 'G0'), ('RANDOM_G5', 'G0')]}, accepted={k: round(sum(r['accepted'][k] for r in R) / len(R), 2) for k in R[0]['accepted']})
E = J('external8.jsonl')
if E:
    out['EXTERNAL-8'] = {}; P = []
    for f in dict.fromkeys(e['family'] for e in E):
        M = {(e['arm'], e['seed']): e for e in E if e['family'] == f}; ks = sorted({k[1] for k in M}); n = next(iter(M.values()))['n']; U = collections.defaultdict(set); [U[k[0]].update(e['solved_ids']) for k, e in M.items()]; g = lambda a, b: con([M[a, s]['solved'] - M[b, s]['solved'] for s in ks], n); I = 'X1' if f == 'oeis_core' else 'X2'
        P.append(dict(id=I, family=f, test='GUIDED - HAND_AUTHOR', bar=.02, **g('GUIDED', 'HAND_AUTHOR')))
        rate = collections.defaultdict(lambda: collections.Counter()); [rate[k[0]].update(e['solved_ids']) for k, e in M.items()]
        out['EXTERNAL-8'][f] = dict(tasks=n, runs=len(ks), arms={a: dict(solve_rate=round(sum(M[a, s]['solved'] for s in ks) / len(ks) / n, 4), distinct_tasks_ever_solved=len(U[a]), false_positives=round(sum(M[a, s]['false_positives'] for s in ks) / len(ks), 2), ops_per_task=round(sum(M[a, s]['spent'] for s in ks) / len(ks) / n)) for a in dict.fromkeys(k[0] for k in M)},
            contrasts={f'{a} - {b}': g(a, b) for a, b in [('GUIDED', 'V6_G2'), ('GUIDED', 'PLAIN'), ('GUIDED', 'GUIDED_SHUFFLED'), ('HAND_GUIDED', 'HAND_AUTHOR'), ('CHAMPION', 'GUIDED'), ('G5', 'NONREC_G5'), ('G5', 'HAND_AUTHOR'), ('V6_G2', 'HAND'), ('V6_G2', 'PLAIN'), ('V6_G2_COMMUTE', 'V6_G2')]},
            per_task_difference={t: round((rate['GUIDED'][t] - rate['HAND_AUTHOR'][t]) / len(ks), 2) for t in sorted(set(rate['GUIDED']) | set(rate['HAND_AUTHOR'])) if abs(rate['GUIDED'][t] - rate['HAND_AUTHOR'][t]) >= .1 * len(ks)})
        # the tasks are a fixed small set, so also resample tasks: would the sign hold for other tasks of this kind?
        ids = sorted(set().union(*U.values())); d = [(rate['GUIDED'][t] - rate['HAND_AUTHOR'][t]) / len(ks) for t in ids] + [0] * (n - len(ids)); q = random.Random(3); b = sorted(sum(q.choices(d, k=n)) / n for _ in range(10000)); out['EXTERNAL-8'][f]['guided_minus_hand_author_ci95_over_tasks'] = [round(b[250], 4), round(b[9749], 4)]; P[-1]['ci95'] = out['EXTERNAL-8'][f]['guided_minus_hand_author_ci95_over_tasks']
    out['EXTERNAL-8']['primary'] = judge(P)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for k, v in out.items():
    print('\n' + k, {a: b for a, b in v.items() if a in ('streams', 'evaluations', 'over_budget', 'lineages', 'search_ops_spread')}); [print('  ', t['id'], t['test'], t.get('family', ''), t['diff'], t['ci95'], 'p', round(t['p'], 5), 'holm', round(t['p_holm'], 5), t['verdict']) for t in v['primary']]
