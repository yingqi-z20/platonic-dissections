from signheight import *
from math import lcm
def period(H,L):
 r=Counter()
 D=Counter()
 for h,e,a in L:
    r[-h]+=e*a
    for k,u,c in L:
       if e==u:D[h-k]+=e*a*c
 V=sorted(x for x,w in D.items()if w)
 lo=V[0];hi=V[-1]
 X={x-lo:w for x,w in r.items()if w}
 if max(X)>=hi-lo or min(X)!=0:return 0
 F=[D[x]for x in range(lo,hi+1)]
 p=F[-1];F=F[:-1]
 p=pow(p,-1,1009)
 a=[X.get(x,0)%1009 for x in range(len(F))]
 b=a.copy()
 for g in range(1,83*H+1):
    u=b[-1]*p
    b=[(v-u*w)%1009 for v,w in zip([0]+b[:-1],F)]

    if b==a:return g
 return 0
def track(f):
 B=base(open('lift.in'))
 T={num:H for num,T,V,h,H in end(open('spaces.out'),open('modp.in'),open('modp.out'))}
 R={i:period(T[i],[(h,e,1)for h,e,b in L])for i,L in B.items()}
 print('first',R)
 P=Counter()
 S=Counter()
 M=Counter()
 for l in f:
    u,eta,m,s,more,v=l.split()
    i=int(u);m=int(m)
    L=[(h,e,b*(1-2*(m>>(j-2)&1))if j>=2 else 1)for j,(h,e,b)in enumerate(B[i])]
    if not R[i]or not cond(L,T[i]):continue
    p=period(T[i],L)
    if not p:continue
    k=lcm(p,R[i]);H=T[i]
    if k<=83*H:
       S[i,int(s),k]+=1
       P[int(s)]+=1
       M[(i,tuple(a for h,e,a in L))]+=1
       yield l,L,k
 print(P,len(M),S.most_common(30))
if __name__=='__main__':
 with open('cut.out','w')as f:
    for l,L,k in track(open('lift.out')):
       print(k,l,end='',file=f)
