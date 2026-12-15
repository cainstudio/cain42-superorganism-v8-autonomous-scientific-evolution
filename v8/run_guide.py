"""GUIDE-8: does the self-taught guide help when everything is charged? Usage: run_guide.py <first seed> <streams> <out.jsonl>"""
import sys, json
from organism8 import *
a, n, out = int(sys.argv[1]), int(sys.argv[2]), open(sys.argv[3], 'w'); NOINV = dict(r1=0, r2=0)
ARMS = dict(PLAIN=(PLAIN, 0, None), V6_G2=(V6_G2, 0, None), HAND=(dict(V6_G2, laws=0, **NOINV), 1, None), AUTHOR=(AUTHOR, 0, None), HAND_AUTHOR=(dict(AUTHOR, **NOINV), 1, None), GUIDED=(GUIDED, 0, None), HAND_GUIDED=(dict(GUIDED, **NOINV), 1, None),
            GUIDED_SHUFFLED=(GUIDED, 0, 'shuffled'), GUIDED_NO_PROPERTIES=(GUIDED, 0, 'no_properties'), GUIDED_ORDER_ONLY=(GUIDED, 0, 'order_only'), GUIDED_NO_INVERSES=(dict(GUIDED, share=0, **NOINV), 0, None), GUIDED_OWN=(dict(GUIDED, own=1), 0, None))
for d in ('string_cipher_dev', 'bitvector_algebra_dev', 'graph_state_dev'):
    for s in range(a, a + n):
        T = tasks(DOMAINS[d], s, 24, DEPTHS)
        for k, (th, sup, ab) in ARMS.items():
            r = stream(DOMAINS[d], T, th, s, unit=UNIT, supplied=DOMAINS[d].handwritten_inverses() if sup else None, ablate=ab); out.write(json.dumps(dict(domain=d, seed=s, arm=k, solved=r['solved'], n=24, false_positives=r['false_positives'], spent=r['spent'], budget=r['budget'], discovery=r['discovery'])) + '\n')
        out.flush()
