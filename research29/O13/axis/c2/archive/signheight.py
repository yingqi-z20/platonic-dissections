from end import *
def base(f):
 return {int(l.split()[0]):tuple(zip(*(iter(map(int,l.split()[1:])),)*3))for l in f}
def cond(L,H):
 X=Counter()
 D=Counter()
 for h,e,a in L:
    X[h]+=a*e
    for k,u,c in L:
       if e==u:D[h-k]+=e*a*c
 U=[x for x,w in X.items()if w]
 V=[x for x,w in D.items()if w]
 if not U or not V or max(U)!=max(V) or X[max(U)]!=D[max(V)]or min(U)+max(V)<H:return False
 return True
def analyze():
 B=base(open('lift.in'))
 T={num:H for num,T,V,h,H in end(open('spaces.out'),open('modp.in'),open('modp.out'))}
 Z=Counter();W=Counter()
 for l in open('lift.out'):
    u,eta,m,s,more,v=l.split()
    i=int(u);m=int(m)
    L=[(h,e,b*(1-2*(m>>(j-2)&1))if j>=2 else 1)for j,(h,e,b)in enumerate(B[i])]
    if not cond(L,T[i]):continue
    Z[int(s)]+=1
    W[i,int(s),sum(a for h,e,a in L)]+=1
    yield l,L
 print(Z,W)
if __name__=='__main__':
 K=Counter()
 for l,L in analyze():
    K[tuple(L)]+=1
 print(len(K))
