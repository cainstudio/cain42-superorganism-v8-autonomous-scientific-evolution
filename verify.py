#!/usr/bin/env python3
"""Offline check. Standard library only: python3 -I verify.py [folder]"""
import sys, os, json, hashlib, subprocess, tempfile
D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)); bad = 0
def ok(c, m):
    global bad; bad += not c; print('PASS' if c else 'FAIL', m)
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); J = lambda p: json.load(open(f'{D}/{p}')); run = lambda *a: subprocess.run([sys.executable, '-I', *a], capture_output=True, text=True, cwd=D)
def listed(p): return dict(reversed(l.rstrip('\n').split('  ', 1)) for l in open(f'{D}/{p}'))
M = listed('MANIFEST.sha256'); F = {os.path.relpath(os.path.join(r, f), D) for r, d, fs in os.walk(D) if '.git' not in r.split(os.sep) and '__pycache__' not in r for f in fs} - {'MANIFEST.sha256'}
ok(F == set(M) and all(h(f'{D}/{f}') == M[f] for f in F & set(M)), f'manifest: {len(M)} files')
Z = listed('v8/FROZEN.sha256'); ok(all(os.path.exists(f'{D}/v8/{f}') and h(f'{D}/v8/{f}') == v for f, v in Z.items()), f'{len(Z)} frozen files unchanged')
ok(hashlib.sha256(open(f'{D}/v8/FROZEN.sha256', 'rb').read()).digest() in open(f'{D}/v8/FROZEN.sha256.tsr', 'rb').read(), 'outside timestamp covers the frozen hash list')
with tempfile.TemporaryDirectory() as t:
    r = run('v8/analyze8.py', 'results', t + '/r.json'); ok(r.returncode == 0 and json.load(open(t + '/r.json')) == J('results/results8.json') and all(J('results/results8.json')[k] == v for k, v in J('results/results8_part1.json').items()), 'statistics recompute exactly from the rows')
R = [json.loads(l) for l in open(f'{D}/results/guide8.jsonl')]; ok(len(R) == len({(r['domain'], r['seed'], r['arm']) for r in R}) == 1440 and all(0 <= r['solved'] + r['false_positives'] <= 24 for r in R), 'GUIDE-8: 1,440 rows, none missing, duplicated or impossible')
Q = [json.loads(l) for l in open(f'{D}/results/recur8.jsonl')]; ok(sorted(q['seed'] for q in Q) == list(range(101, 125)), 'RECUR-8: all 24 registered lineages, once each')
r = run('checks/rescore.py', 'results/programs8.jsonl', 'results/guide8.jsonl'); ok(r.returncode == 0 and json.loads(r.stdout) == dict(tasks=14400, rows=600, rows_with_same_score=600, programs_that_do_not_fit_visible_examples=0), 'separate scorer agrees on 14,400 tasks')
r = run('checks/second_stats.py', 'results', 'results/results8.json'); ok(r.returncode == 0 and '13 of 13 primary tests agree' in r.stdout, 'second statistics code, different method: 13 of 13 primary tests agree')
g = J('governance/governance_results.json'); ok(g['passed'] == g['total'] == len(g['tests']) == 32 and all(x['passed'] for x in g['tests']), 'governance record: 32 of 32')
G = J('GATES.json'); ok([t['id'] for e in J('results/results8.json').values() for t in e['primary'] if t['verdict'] == 'SUPPORTED'] == ['G1', 'G2', 'G3', 'G4', 'R4'], '5 of 13 primary tests supported, 8 not')
ok(G['gates']['C_transfer_across_unfamiliar_domains']['status'] == G['gates']['E_reliable_recursive_improvement']['status'] == 'FAILED' and G['gates']['G_external_replication']['status'] == 'NOT STARTED' and [G[k] for k in ('overall', 'AGI', 'RSI', 'LEVEL_E', 'independent_external_replications')] == ['NOT ACHIEVED', 'NOT ESTABLISHED', 'EXPERIMENTAL', 'NOT ESTABLISHED', 0], 'scientific status not promoted')
print('RESULT:', 'FAILED' if bad else 'PASSED'); sys.exit(bad > 0)
