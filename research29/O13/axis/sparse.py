from linear import *
from fractions import Fraction
def reject(P,d=1):
 H={}
 ids=sorted({j for f in P for u in f for j,x in enumerate(u)if x})
 T=[(0,)*len(next(iter(P[0])))]
 for j in ids:
    for v in list(T):
        for s in range(-d,d+1):
            if s and sum(map(abs,v))+abs(s)<=d:T.append(v[:j]+(s,)+v[j+1:])
 for f in P:
    for u in set(add(x,v)for x in f for v in T):
      r={add(v,u,1,-1):c for v,c in f.items()if c}
      while r:
        j=max(r,key=lambda a:(sum(map(abs,a)),a))
        if not any(j):return True
        if j not in H:H[j]=r;break
        a=Fraction(r[j],H[j][j])
        for v,c in H[j].items():
            b=r.get(v,0)-a*c
            if b:r[v]=b
            else:r.pop(v,None)
 return False
if __name__=='__main__':
 for k,A,V,L in survivors():
    if k[0]not in [194,502,698,744,772,785]:continue
    for R in V:
        n,P=linforms(k[1],A,R)
        E=reduce(P)
        if E is not None:print(k[0],R,reject(E,2))
