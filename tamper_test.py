#!/usr/bin/env python3
"""Each change below must make verify.py fail, even when the manifest is rebuilt to hide it."""
import os, shutil, subprocess, sys, tempfile, hashlib, json
D = os.path.dirname(os.path.abspath(__file__)); n = 0
def seal(t):
    fs = sorted(os.path.relpath(os.path.join(r, f), t) for r, d, x in os.walk(t) for f in x if f != 'MANIFEST.sha256'); open(t + '/MANIFEST.sha256', 'w').writelines(f"{hashlib.sha256(open(os.path.join(t, f), 'rb').read()).hexdigest()}  {f}\n" for f in fs)
def edit(f, g):
    def go(t): s = open(f'{t}/{f}').read(); z = g(s); assert z != s; open(f'{t}/{f}', 'w').write(z)
    return go
def row(f, i, **k):
    def g(s): l = s.splitlines(); l[i] = json.dumps(dict(json.loads(l[i]), **k)); return '\n'.join(l) + '\n'
    return edit(f, g)
T = [('unchanged copy', None, False, 0), ('one byte, manifest not rebuilt', edit('README.md', lambda s: s + ' '), False, 1), ('deleted file', lambda t: os.remove(t + '/LIMITATIONS.md'), False, 1), ('extra file', lambda t: open(t + '/x', 'w').write('x'), False, 1),
     ('GUIDE-8 score raised, resealed', row('results/guide8.jsonl', 6, solved=24), True, 1), ('GUIDE-8 row deleted, resealed', edit('results/guide8.jsonl', lambda s: s.split('\n', 1)[1]), True, 1), ('frozen analysis edited, resealed', edit('v8/analyze8.py', lambda s: s + '\n#'), True, 1), ('preregistration edited, resealed', edit('v8/PREREGISTRATION.md', lambda s: s + '.'), True, 1),
     ('null result turned into a success, resealed', edit('results/results8.json', lambda s: s.replace('NOT SUPPORTED', 'SUPPORTED')), True, 1), ('recursion lineage deleted, resealed', edit('results/recur8.jsonl', lambda s: s.split('\n', 1)[1]), True, 1), ('failed gate marked passed, resealed', edit('GATES.json', lambda s: s.replace('FAILED', 'PASSED')), True, 1),
     ('replication claimed, resealed', edit('GATES.json', lambda s: s.replace('"independent_external_replications": 0', '"independent_external_replications": 1')), True, 1)]
for name, f, reseal, want in T:
    with tempfile.TemporaryDirectory() as d:
        t = d + '/r'; shutil.copytree(D, t, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        if f: f(t)
        if reseal: seal(t)
        got = subprocess.run([sys.executable, '-I', t + '/verify.py', t], capture_output=True).returncode; good = (got != 0) == bool(want); n += good; print('PASS' if good else 'FAIL', name)
print(f'{n} of {len(T)} as expected'); sys.exit(n != len(T))
