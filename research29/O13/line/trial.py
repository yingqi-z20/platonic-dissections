import verify as v
from model import solve
import time
t=time.monotonic()
L=v.initial()
open('restart.in','w').write(v.records(L))
for name,W,R in L:
    if not name.startswith('L2') or len(R)!=2:continue
    for d,c,cap in [(3,130,350),(4,160,800),(5,180,2000),(6,220,8000),(6,255,20000)]:
        if not W:break
        rows,M,P=v.build(R,d,c)
        Q=[]
        for j,s in enumerate(W):
            b=v.test(rows,s,'glucose4',cap,(M.n,M.cnf)) if d<6 else solve(rows,M,s,cap,'glucose4')
            if d==6:print('item',name,d,c,j,s,b,round(time.monotonic()-t,2),flush=True)
            if b is not False:Q.append(s)
        print(name,d,c,len(W),len(Q),round(time.monotonic()-t,2),flush=True)
        W=Q
