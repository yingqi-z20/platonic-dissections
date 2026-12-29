from permuteI import *
from pathlib import Path
def remaining():
 V={v for v in product(range(13),repeat=3)if sum(v)<13}
 for j in range(1,4):
    C=lambda x:[(a,b,c)for a,b,c in [(x[k],x[k-1],x[k-2]) for k in range(j)]]
    T={v for v in V if any(a>=5 and b<2 and c<2 for a,b,c in C(v))}
    yield j,V-T
def run(rev):
 table=include(rev)
 with ex.Solver()as sl:
  for p in range(20):
    for j,V in remaining():
        q=sl.solve(V,4500,int(p>0))
        if q:
            print('solved',j,len(V),sl.nodes,rev,flush=True)
            save(q,table,'13cap'+str(j))
            return True
    if p%5==0:print('retry',p,sl.nodes,flush=True)
if __name__=='__main__':run(False)or run(True)
