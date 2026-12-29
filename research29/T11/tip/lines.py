"""Select mutually disjoint periodic B paths starting at positions in the corner."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ray import *
from random import Random
from collections import Counter
def templates(v,h):
    r=tuple(11*((i==h)-(i==v)) for i in range(4))
    for comp,S in enumerate(parts[:2]):
        back=rays(S,S[0],{sub(V,r)})[sub(V,r)]
        ar=[(add(z,r),q) for z,q in reversed(back)]
        assert ar[0]==(V,S[0]) and ar[-1]==(r,S[0])
        ar.pop()
        a=ar+[(add(z,r),q) for z,q in ar]
        for i in range(len(ar)):
            z,q=ar[i]
            old=[ab[k[1],inv[k][1]] for y,k in a[i:i+len(ar)]]
            F=[]
            for j in range(i,i+len(ar)):
                u,k=a[j];u=sub(u,z)
                e=old[j-i];b=add(u,d(e))
                F.append((u,k,e,b,ab[k[1],B[old[j-i-1]]]))
            y=add(F[0][0],d(F[0][4]))
            assert y==sub(F[-1][3],r)
            if y[h]!=-7 or any(u[h]<-6 or b[h]<-6 for u,k,e,b,g in F):continue
            for g in range(24):
                if A[g]!=q[1] or d(g)[h]!=-7 or g==old[0]:continue
                if (q[0]+ph[g])%11 not in C:continue
                yield comp,g,F
def generate(tag,W,kind=0):
    layer=tag//10;v=tag%10;h=3-v
    axes=[a for a in range(4) if a not in (v,h)]
    sep=35 if v in (0,3) else 99
    origin=((1,1,7)[layer-1]-layer*v)%11
    def phase(x):return (origin+sum(ix*i for i,ix in enumerate(x)))%11
    pats=list(templates(v,h))
    print('templates',len(pats))
    all=[]
    for index,(comp,g,F) in enumerate(pats):
        lo=[max(sep-min(min(u[i],b[i]) for u,k,e,b,t in F),sep-d(g)[i]) for i in range(4)]
        high=[W-d(g)[i] for i in range(4)]
        low=W-min(min(u[h],b[h]) for u,k,e,b,t in F)
        print(index,comp,'len',len(F),'first',F[0][1],'g',g,'depth',low-W,'margin',[lo[i]-sep for i in axes])
        startC=F[0][1][0]
        for i in range(lo[axes[0]],high[axes[0]]):
            for j in range(lo[axes[1]],high[axes[1]]):
                root=[0]*4;root[axes[0]]=i;root[axes[1]]=j
                root[h]=low;root[v]=-i-j-low
                b=(startC-phase(root))*pow(h-v,-1,11)%11;root[h]+=b;root[v]-=b
                if root[h]>=W+7:continue
                assert phase(root)==startC
                dst=add(root,d(g));pos=tuple(dst[k] for k in range(4) if k!=v)+(3+B[g],)
                # All pairs in this period modulo the repeated direction.
                seq=[(i+u[axes[0]],j+u[axes[1]],*k) for u,k,e,y,t in F]
                if len(set(seq))!=len(seq):continue
                all.append((comp,index,pos,seq))
    print('launches',len(all),Counter(x[1] for x in all))
    if kind:Random(kind).shuffle(all)
    use=set();taken=set();ports=[]
    for c,i,p,z in all:
        if p in use or any(t in taken for t in z):continue
        use.add(p);taken.update(z);ports.append((i,p))
    print('ports',len(ports),Counter(i for i,p in ports),flush=True)
    return pats,ports
def write(tag,w,file,seed=0):
    pats,ports=generate(tag,w,seed)
    with open(file,'w') as f:
        print(tag,w,len(pats),len(ports),file=f)
        for c,g,F in pats:
            print(c,g,len(F),*(t for u,k,e,y,j in F for t in (e,j)),file=f)
        for i,p in sorted(ports):print(*p,i,file=f)
if __name__=='__main__':write(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],*map(int,sys.argv[4:]))
