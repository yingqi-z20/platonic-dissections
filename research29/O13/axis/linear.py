from shape import *
def unit(a,R):
 n=len(a)
 return [(t if not t==3 and x==1 else 3 if t==3 and(x==2 or i in(0,n-1)and x==3)else 0)for i,(x,t)in enumerate(zip(a,R))]
def linforms(a,A,R):
 # Each coefficient is a Laurent monomial in formal units (one or two free variables per entry).
 n=len(A)
 U=unit(a,R)
 start=0 if U[0]else n-1 if U[-1]else None
 x={};y={};z={};w={}
 ix=0
 def make(k):
    nonlocal ix
    ix+=1
    if k:return ix,-ix
    ix+=1
    return ix-1,ix
 for i,g in enumerate(R):
    if g&1:
        x[i],z[i]=(0,0)if i==start else make(U[i]&1)
    if g&2:
        if i==start:y[i],w[i]=0,0
        elif start is not None and i in (0,n-1):y[i],w[i]=x[i],z[i]
        else:y[i],w[i]=make(U[i]&2)
 # rows 1=(x,y), 2=(w,z), 3=x*,y*; 4=w*,z*
 eq={}
 for k,(r,s,l,m,rev)in enumerate(((x,y,z,w,1),(x,y,z,w,-1),(x,y,y,x,-1),(w,z,z,w,-1))):
    for p,q,sig in [(r,l,1),(s,m,-1)]:
       for i,u in p.items():
          for j,v in q.items():
            e=add(A[i],A[j],1,rev)
            f=eq.setdefault((k,e),Counter())
            d=[0]*ix
            if u:d[abs(u)-1]+=1 if u>0 else -1
            if v:d[abs(v)-1]+=1 if v>0 else -1
            f[tuple(d)]+=sig
 def bar(q):
    pairs=[]
    for i,c in q.items():
        j=(z if q is x else x if q is z else w if q is y else y)[i]
        if c:pairs.append((c,j))
    return pairs
 swaps=bar(x)+bar(y)
 def conjugate(t):
    d=list(t)
    for i,j in swaps:
        if j==-i:d[i-1]=-t[i-1]
        else:d[i-1],d[j-1]=t[j-1],t[i-1]
    return tuple(d)
 P=list(eq.values())
 P+= [Counter({conjugate(v):c for v,c in f.items()})for f in eq.values()]
 return ix,P
def reduce(P):
 from fractions import Fraction
 while True:
    piv=None;best=None
    H=[]
    for f in P:
        g={u:v for u,v in f.items() if v}
        if not g:continue
        if len(g)==1:return None
        H.append(g)
        if len(g)!=2:continue
        (u,v),(r,s)=tuple(g.items())
        d=add(u,r,1,-1)
        for j,c in enumerate(d):
            if abs(c)==1:
                if c==-1:d=tuple(-x for x in d);v,s=s,v
                score=sum(map(abs,d))
                if best is None or score<best:
                    piv=(d,j,Fraction(-s,v));best=score
                break
    if piv is None:return H
    d,j,w=piv
    P=[]
    for f in H:
        g=Counter()
        for u,c in f.items():
           e=u[j]
           v=add(u,d,1,-e)if e else u
           g[v]+=c*w**e if e else c
        P.append(g)
def possible():
 for k,A,V,L in survivors():
    for R in V:
       n,P=linforms(k[1],A,R)
       E=reduce(P)
       if E is not None:yield k,A,R,n,E,L
if __name__=='__main__':
 T=Counter();S=Counter();K=set()
 for k,A,R,n,E,L in possible():
    K.add(k);S[len(k[1])]+=1
    T[len({i for f in E for v in f for i,x in enumerate(v)if x})]+=1
 print(len(K),S,T)
