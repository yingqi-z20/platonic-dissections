from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from line_sat import *
def unitshape(r):
    n=0
    for k in r:n=gcd(n,k)
    return tuple(v//n for v in r)
def shapes(R,m):
    for total in range(2,2*m+1):
        for x in range(1,total):
            if gcd(x,total)==1:
                y=total-x
                r=unitshape(tuple(x*a+y*b for a,b in zip(*R)))
                if max(r)>m:continue
                yield r
def local(r,d,N=13,side=0):
    # p_N - eps or a near-apex tetrahedral stratum
    def yes(u):
        W=wall(u)
        return all(-2*N+(side*(i==0))*-2 < v <= -2*side*(i==0)for i,v in enumerate(W))
    pts=[q for q in cloud(min(2*N-1,d),N) if yes(q)]
    D=[[act(I[h],r[j*3:j*3+3])for h in range(48)]for j in range(3)]
    rows=[];var={};n=0
    for q in pts:
        row=[]
        for i in range(3):
            M=[]
            for h in range(48):
                p=lin(q,D[i][h],-1)
                if (p,h) not in var:
                    ok=all(yes(lin(p,D[j][h]))for j in range(3))
                    n+=ok;var[p,h]=n if ok else 0
                M.append(var[p,h])
            row.append(M)
        rows.append(row)
    return rows
def main():
    m=int(sys.argv[1]);start=time.monotonic()
    for name,a,W,R in parse(sys.stdin):
      for r in shapes(R,m):
        p=sorted(r[::3])[1]
        q=max(r)
        X=W[:]
        for d,N,c,cap in [(q+1,500,0,3000),(q+1,500,1,3000),(2*q,500,0,7000),(2*q,500,1,7000),(min(2*q+2,12),500,0,20000)]:
            if d>=13:continue
            rows=local(r,d,N,c)
            res=[test(rows,S,'cadical195',cap)for S in X]
            print(name,p,q,d,c,len(X),res.count(True),res.count(None),round(time.monotonic()-start,2),file=sys.stderr,flush=True)
            X=[S for S,b in zip(X,res) if b is not False]
            if not X:break
        if X:printone(name+'_'+str(p)+'_'+str(q),a,X,[r]);sys.stdout.flush()
if __name__=='__main__':main()
