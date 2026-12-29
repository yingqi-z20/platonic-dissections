from gaps import *
from itertools import product
def raw():
 L=list(read())
 for s in open('lb.out'):
    j,m,b,e,r,*v=map(int,s.split())
    yield j,L[j],tuple(zip(v[::3],v[1::3],v[2::3]))
def good(T):
 m,b,U=T[1];w=T[2]
 a=[p-q for y,p,q in w[:m]if p!=q]
 z=[p-q for y,p,q in w[m:]if p!=q]
 if not z and a[0]*a[-1]<0:return False
 if len(z)==1 and a[0]*a[-1]<0 and z[0]*a[0]<0 and z[0]*a[-1]<0:return False
 return True
def cases():
 V={}
 for T in raw():
    if good(T):
       m,b,U=T[1]
       a=tuple(p+q for y,p,q in T[2][:m])
       V.setdefault((T[0],a),[]).append(T)
 return V
if __name__=='__main__':
 L=cases();print(len(L),sum(map(len,L.values())),Counter((len(a),sum(a))for (j,a)in L))
 M=Counter(a for j,a in L)
 print(len(M),M.most_common(16))
def refine(U):
 A=tuple(tuple(sum(x[:i])for x in U)for i in range(len(U[0])+1))
 yield A
 if len(U)==2:
    gaps=set(add(x,y,1,-1)for x,y in product(A,A))
    seen=set()
    for x,y in combinations(gaps,2):
        l,m=add(x,y,1,-1)
        if l*m>=0:continue
        w=primitive(tuple(abs(m)*a+abs(l)*b for a,b in A))
        if w not in seen:seen.add(w);yield tuple((x,)for x in w)
def supports(a):
 def ranks(i,u):
    if i==0 or i==len(a)-1:return [3]
    return [1,2] if u==1 else [1,2,3]
 for R in product(*(ranks(i,u)for i,u in enumerate(a))):
    if R[a.index(1)]==1:yield R
def checks(A,R):
 # Δ= [[r,b],[b',r']], prime=coefficient conjugate. Require every minor of Δ and Δ^* zero.
 c=Counter();d=Counter();f=Counter()
 for i,a in enumerate(A):
    for j,b in enumerate(A):
        r,s=R[i],R[j]
        y=add(a,b,1,-1)
        if r&s:
           z=(r&s).bit_count()
           d[y]+=z
           c[add(a,b)]+=z
        f[y]+=(r&1)*(s>>1)+(s&1)*(r>>1)
 return all(1 not in t.values() for t in (c,d,f))
def survivors():
 for k,L in cases().items():
   j,a=k;U=L[0][1][2]
   for A in refine(U):
     V=[]
     for R in supports(a):
        if checks(A,R):V.append(R)
     if V:yield k,A,V,L
