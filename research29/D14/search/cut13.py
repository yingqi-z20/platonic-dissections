from explore import *
from random import Random
rng=Random(103)
S=lambda h:{v for v in product(range(h),repeat=3)if sum(v)<h}
V=S(13)
def split(k=2,steps=100):
 M={v for v in V if v[2]>=k}
 T=V-M
 print(k,len(M),len(T),flush=True)
 n=len(M)%7
 for add in (True,False):
    for x,y in product(range(0,10,2),repeat=2):
        if x+y>10-k:continue
        W=[(a+x,b+y,z+k-(2 if add else 0))for a,b,z in product(range(2),repeat=3)]
        for u in combinations(W,7-n if add else n):
            if add and not set(u)<=T:continue
            if not add and not set(u)<=M:continue
            A=M^set(u);B=V-A
            yield A,B
def go():
 with Solver()as sl:
    for k in (2,3,4,5,6,7):
        for itr,(A,B)in enumerate(split(k)):
            if itr%70==0:print('try',k,itr,sl.nodes,flush=True)
            if len(A)>len(B):A,B=B,A
            if not (sol:=sl.solve(A,1000,0)):continue
            for _ in range(5):
                if (q:=sl.solve(B,4000,1)):
                    print('solved',k,itr,len(sol),len(q),sl.nodes,flush=True)
                    (path/'S13.json').write_text(json.dumps(sol+q,separators=(',',':'))+'\n')
                    return
if __name__=='__main__':go()
