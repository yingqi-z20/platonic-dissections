from generate import *
from classes import init
from sat import test,act
from satcomp import wall
from itertools import product
R=(0,0,0,-1,1,-2,-1,1,0)
U=(0,0,0,-1,-1,0,0,0,0)
def local(H,d,N=6,side=0):
    def inside(q,must):
        M,r=q[:3],q[3:]
        for j,(a,b)in enumerate(zip(wall(M),wall(r))):
            b+=2*int(j==0 and side)
            if must:
                if not -2<=a<=0 or a*N+b>0 or 5*(a*N+b)<-13*N:return False
            elif a>=0 and a*N+b>0:return False
        return True
    M=[zero,(-2,0,0)]+[(-1,a,b)for a,b in [(1,0),(0,1),(-1,0),(0,-1)]]
    pts=[m+r for m in M[:H] for r in product(range(-d,d+1),repeat=3)
         if sum(r)%2==0 and inside(m+r,True)]
    D=[[act(I[h],U[j:j+3])+act(I[h],R[j:j+3])for h in range(48)]for j in (0,3,6)]
    n=0;labels={};rows=[];force=[]
    def ok(z,j,h):
       if not inside(z,False):return False
       return side or any(z)or j==0 and ev(h,1)==1
    for q in pts:
        row=[]
        for i in range(3):
            V=[]
            for h in range(48):
                p=lin(q,D[i][h],-1)
                if(p,h)not in labels:
                    take=all(ok(lin(p,D[j][h]),j,h)for j in range(3))
                    n+=take;labels[p,h]=n if take else 0
                v=labels[p,h]
                if not any(q)and v:force.append([v])
                V.append(v)
            row.append(V)
        rows.append(row)
    return rows,(n,force)
if __name__=='__main__':
 T=init()[7825]
 for N in [7,10,16,25]:
  for H,d in [(1,3),(1,5),(6,2),(6,3),(6,4),(6,5)]:
    rows,cs=local(H,d,N)
    x=test(rows,T,'cadical195',5000,cs)
    print(N,H,d,len(rows),x,flush=True)
    if x is False:break
