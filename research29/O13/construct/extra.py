import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from line_sat import *
def make(T,d,c=0,ac=4):
    L=list(cloud(d,13))
    def good(u):return max(wall(u))<=0 and (not c or sum(u)<=-2)
    pts=[q for q in L if good(q)]
    D=[[act(I[h],v[j*3:j*3+3])for h in range(48)]for j in range(3) for v in T]
    rows=[];var={};n=0
    for q in pts:
        row=[]
        for i in range(3):
            M=[]
            for h in range(48):
                p=lin(q,D[i][h],-1)
                if (p,h) not in var:
                    ok=True
                    for j in range(3):
                        u=lin(p,D[j][h])
                        if not good(u) or (ac==4 and u==zero and (j or ev(h,1)!=1)):
                            ok=False;break
                    n+=ok;var[p,h]=n if ok else 0
                M.append(var[p,h])
            row.append(M)
        rows.append(row)
    return rows
if __name__=='__main__':
    t=time.monotonic()
    for name,a,W,R in parse(sys.stdin):
        d=max(-v for v in R[0][0::3])
        for r,c,cap in [(d+3,0,3000),(d+3,1,3000),(d+5,0,10000),(12,0,50000),(12,1,50000)]:
            rows=make(R,min(r,12),c,a)
            res=[test(rows,S,'cadical195',cap) for S in W]
            print(name,r,c,len(W),res,round(time.monotonic()-t,2),file=sys.stderr,flush=True)
            W=[S for S,b in zip(W,res) if b is not False]
            if not W:break
        if W:printone(name,a,W,R)
