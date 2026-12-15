"""Reads the official OEIS data export and keeps every sequence with keyword 'core', in the format external.py expects.
Replaces external.py's download step, which used OEIS's search page. That page answered 403 and robots.txt excludes it. The selection rule is unchanged.
Usage: curl -sL https://codeload.github.com/oeis/oeisdata/tar.gz/<commit> | python3 load_oeis.py <out.json>"""
import sys, json, re, tarfile
rows = {}; n = 0
with tarfile.open(fileobj=sys.stdin.buffer, mode='r|gz') as T:
    for m in T:
        if not m.isfile() or not m.name.endswith('.seq'): continue
        n += 1; s = T.extractfile(m).read().decode('utf-8', 'replace'); k = re.search(r'^%K A\d+ (.*)$', s, re.M)
        if not k or 'core' not in k[1].strip().split(','): continue
        f = lambda c: ''.join(re.findall(rf'^%{c} A\d+ ?(.*)$', s, re.M)); num = int(re.search(r'A(\d+)\.seq$', m.name)[1])
        rows[num] = dict(id=f'A{num:06d}', name=f('N'), keyword=k[1].strip(), offset=int(f('O').split(',')[0]), data=[int(v) for v in (f('S') + f('T') + f('U')).replace(' ', '').split(',') if v])
json.dump([rows[k] for k in sorted(rows)], open(sys.argv[1], 'w'), indent=0); print(n, 'sequences read,', len(rows), 'core')
