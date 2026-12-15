"""Re-runs GUIDE-8 streams and saves every program found, without saying which are right. Usage: export_programs.py <source folder> <guide8.jsonl> <out.jsonl>"""
import sys, json, os
sys.dont_write_bytecode = True; src, ref, out = map(os.path.abspath, sys.argv[1:4]); sys.path.insert(0, src); os.chdir(src)
import organism8 as O
R = {(r['domain'], r['seed'], r['arm']): r for r in map(json.loads, open(ref))}; S = {}
for l in open('run_guide.py'): S.setdefault('src', []).append(l)
NI = dict(r1=0, r2=0); ARMS = dict(GUIDED=(O.GUIDED, 0, None), HAND_AUTHOR=(dict(O.AUTHOR, **NI), 1, None), V6_G2=(O.V6_G2, 0, None), AUTHOR=(O.AUTHOR, 0, None), GUIDED_SHUFFLED=(O.GUIDED, 0, 'shuffled')); real = O.correct; same = n = 0
with open(out, 'w') as f:
    for d, s in sorted({k[:2] for k in R}):
        D = O.DOMAINS[d]; T = O.tasks(D, s, 24, O.DEPTHS)
        f.write(json.dumps(dict(domain=d, seed=s, hidden=[t['test'] for t in T], train=[t['train'] for t in T])) + '\n')
        for a, (th, sup, ab) in ARMS.items():
            P = [None] * 24; ix = {id(t['test']): i for i, t in enumerate(T)}
            def keep(dom, sol, tests): P[ix[id(tests)]] = sol; return real(dom, sol, tests)
            O.correct = keep; r = O.stream(D, T, th, s, unit=O.UNIT, supplied=D.handwritten_inverses() if sup else None, ablate=ab); n += 1; same += all(r[k] == R[d, s, a][k] for k in ('solved', 'false_positives', 'spent', 'discovery'))
            f.write(json.dumps(dict(domain=d, seed=s, arm=a, programs=P)) + '\n')
print(f'{same} of {n} re-run rows identical to the published ones')
