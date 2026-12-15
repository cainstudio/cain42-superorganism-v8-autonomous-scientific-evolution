import time
from organism8 import *
t0=time.time(); S=range(820,832); D3=DEV+('graph_state_dev',); T={(d,s):tasks(DOMAINS[d],s,24,DEPTHS) for d in D3 for s in S}; H=lambda d: DOMAINS[d].handwritten_inverses()
def show(n,th,sup=False,**k): 
    r=[[stream(DOMAINS[d],T[d,s],th,s,unit=UNIT,supplied=H(d) if sup else None,**k) for s in S] for d in D3]; print(f'{n:34s}',[round(sum(x['solved'] for x in q)/288,3) for q in r],round(sum(x['solved'] for q in r for x in q)/864,3),'ops',round(sum(x['spent'] for q in r for x in q)/864),'max over budget',max(x['spent']/x['budget'] for q in r for x in q),round(time.time()-t0),flush=True)
show('V6_G2',V6_G2); show('HAND',dict(V6_G2,r1=0,r2=0,laws=0),1); show('AUTHOR',AUTHOR); show('HAND+AUTHOR',dict(AUTHOR,r1=0,r2=0),1); show('GUIDED',GUIDED); show('HAND+GUIDED',dict(GUIDED,r1=0,r2=0),1)
for a in ('shuffled','no_properties','order_only','no_inverse_order'): show('GUIDED '+a,GUIDED,ablate=a)
show('GUIDED no inverses',dict(GUIDED,r1=0,r2=0,share=0)); show('GUIDED on V6 policy',dict(V6_G2,dreams=300))
for k in (dict(dreams=100),dict(dreams=800),dict(own=1),dict(own=4),dict(dreams=100,own=4),dict(t1=3,t2=8),dict(t1=1,t2=3)): show('GUIDED '+str(k),dict(GUIDED,**k))
