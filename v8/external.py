"""Transfer to two task families written outside this project. Selection is by rule, fixed before any OEIS data was fetched.
1. Hacker's Delight: every problem with one or two word inputs from the 25 used by Gulwani et al. (PLDI 2011), written here from their definitions.
2. OEIS: every sequence with keyword 'core' that is not a table or a constant and has 12 terms of size at most 10^15. Input n, output a(n); 6 visible terms, the next 6 hidden.
Usage: external.py fetch <oeis.json> | external.py run <oeis.json> <recursion rows.jsonl> <champion.json> <out.jsonl>"""
import sys, json, random, time, urllib.request, collections
from organism8 import *
s = lambda a: a - (1 << 32) if a >> 31 else a
nlz = lambda a: 32 - a.bit_length()
def nxt(x):
    if x == 0: return 0
    c = x & -x; r = (x + c) & M32; return (((r ^ x) >> 2) // c | r) & M32
HD = dict(p01=(1, lambda x: x & (x - 1)), p02=(1, lambda x: x & (x + 1)), p03=(1, lambda x: x & -x), p04=(1, lambda x: x ^ (x - 1)), p05=(1, lambda x: x | (x - 1)), p06=(1, lambda x: x | (x + 1)), p07=(1, lambda x: ~x & (x + 1)), p08=(1, lambda x: ~x & (x - 1)),
    p09=(1, lambda x: abs(s(x))), p10=(2, lambda x, y: int(nlz(x) == nlz(y))), p11=(2, lambda x, y: int(nlz(x) < nlz(y))), p12=(2, lambda x, y: int(nlz(x) <= nlz(y))), p13=(1, lambda x: (s(x) > 0) - (s(x) < 0)), p14=(2, lambda x, y: (x + y) >> 1), p15=(2, lambda x, y: (x + y + 1) >> 1),
    p16=(2, lambda x, y: max(s(x), s(y))), p17=(1, lambda x: (((x | (x - 1)) + 1) & x)), p18=(1, lambda x: int(x != 0 and x & (x - 1) == 0)), p20=(1, nxt), p22=(1, lambda x: bin(x).count('1') & 1), p23=(1, lambda x: bin(x).count('1')), p24=(1, lambda x: 0 if x == 0 else 1 << (x - 1).bit_length()), p25=(2, lambda x, y: (x * y) >> 32))
def hd_tasks():
    out = []; D = DOMAINS['word32']
    for k, (n, f) in HD.items():
        r = random.Random('hd|' + k); pts = []; special = [0, 1, 8, 2**31, M32, 12]
        for i in range(26):
            a = tuple((special[i] if i < 3 else r.getrandbits(32) if r.random() < .6 else r.getrandbits(r.choice((4, 8, 16)))) if j == 0 else (r.getrandbits(32) if i % 2 else a0_like(r)) for j in range(n)); pts.append((a, f(*a) & M32))
        out.append(dict(id=k, train=pts[:6], test=pts[6:] + [((q,) * n, f(*(q,) * n) & M32) for q in special]))
    return out
def a0_like(r): return r.getrandbits(r.choice((4, 8, 16, 32)))
def fetch(p):
    rows = {}; start = 0
    while True:
        q = urllib.request.Request(f'https://oeis.org/search?q=keyword:core&fmt=json&start={start}', headers={'User-Agent': 'research-script'}); d = json.load(urllib.request.urlopen(q, timeout=60)); d = d.get('results') if isinstance(d, dict) else d
        if not d: break
        for x in d: rows[x['number']] = dict(id=f"A{x['number']:06d}", name=x['name'], keyword=x['keyword'], offset=int(x['offset'].split(',')[0]), data=[int(v) for v in x['data'].split(',')])
        start += 10; time.sleep(2)
        if start > 400: break
    json.dump([rows[k] for k in sorted(rows)], open(p, 'w'), indent=0); print(len(rows), 'sequences')
def oeis_tasks(p):
    out = []
    for x in json.load(open(p)):
        if set(x['keyword'].split(',')) & {'tabl', 'tabf', 'cons'} or len(x['data']) < 12 or max(map(abs, x['data'][:12])) > ZL: continue
        pts = [((x['offset'] + i,), v) for i, v in enumerate(x['data'][:12])]; out.append(dict(id=x['id'], train=pts[:6], test=pts[6:]))
    return out
def run(p, recp, champ, out):
    F = dict(hackers_delight=('word32', hd_tasks()), oeis_core=('integer', oeis_tasks(p))); L = [json.loads(l) for l in open(recp)]; print({k: len(v[1]) for k, v in F.items()}); o = open(out, 'w')
    for fam, (dn, T) in F.items():
        dom = DOMAINS[dn]
        for row in L:
            sd = row['seed']; order = list(range(len(T))); random.Random(f'order|{sd}').shuffle(order); tk = [T[i] for i in order]; P = row['policies']
            NI = dict(r1=0, r2=0); H = dom.handwritten_inverses(); C = json.load(open(champ))['policy']
            arms = dict(PLAIN=(PLAIN, None, None), V6_G2=(V6_G2, None, None), V6_G2_COMMUTE=(dict(V6_G2, laws=2), None, None), HAND=(dict(V6_G2, laws=0, **NI), H, None), HAND_AUTHOR=(dict(AUTHOR, **NI), H, None), AUTHOR=(AUTHOR, None, None), GUIDED=(GUIDED, None, None), HAND_GUIDED=(dict(GUIDED, **NI), H, None),
                        GUIDED_SHUFFLED=(GUIDED, None, 'shuffled'), CHAMPION=(C, None, None), G5=(P['G5'], None, None), NONREC_G5=(P['NONREC_G5'], None, None), RANDOM_G5=(P['RANDOM_G5'], None, None))
            for a, (th, sup, ab) in arms.items():
                r = stream(dom, tk, th, sd, unit=UNIT, supplied=sup, ablate=ab); o.write(json.dumps(dict(family=fam, seed=sd, arm=a, solved=r['solved'], n=r['n'], false_positives=r['false_positives'], spent=r['spent'], n_r1=r['n_r1'], n_r2=r['n_r2'], solved_ids=[tk[i]['id'] for i, v in enumerate(r['per_task']) if v])) + '\n')
            o.flush()
if __name__ == '__main__': fetch(sys.argv[2]) if sys.argv[1] == 'fetch' else run(*sys.argv[2:6])
