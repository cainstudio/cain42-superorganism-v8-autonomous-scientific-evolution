"""Champion against its starting policy on fresh tasks. Usage: confirm_champion.py <champion.json> <first seed> <streams> <out.jsonl>"""
import sys, json
from organism8 import *
C = json.load(open(sys.argv[1]))['policy']; a, n, o = int(sys.argv[2]), int(sys.argv[3]), open(sys.argv[4], 'w')
for d in DEV + ('graph_state_dev',):
    for s in range(a, a + n):
        T = tasks(DOMAINS[d], s, 24, DEPTHS)
        for k, th in (('CHAMPION', C), ('GUIDED', GUIDED), ('V6_G2', V6_G2)): r = stream(DOMAINS[d], T, th, s, unit=UNIT); o.write(json.dumps(dict(domain=d, seed=s, arm=k, solved=r['solved'], n=24, false_positives=r['false_positives'], spent=r['spent'], budget=r['budget'])) + '\n')
