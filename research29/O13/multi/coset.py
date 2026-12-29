from family import *
from collections import Counter
from functools import lru_cache
def det(S):
 r=[[0]*3 for _ in range(3)]
 for s in sum(S,()):
    for i,v in enumerate(G[s]):r[abs(v)-1][i]+=1 if v>0 else -1
 return sum(r[i][0]*(r[(i+1)%3][1]*r[(i+2)%3][2]-r[(i+2)%3][1]*r[(i+1)%3][2])for i in range(3))
def allc(H,ty,common=None):
 J=[((),H)]
 for f in ty:
    L=[]
    ch=[s for s in cosets(int(f))if set(s)<=set(H)]
    for s,T in J:
        st=[(w,tuple(x for x in T if left(x,w)==w))for w in ch if min(left(x,w)for x in T)==w]
        for w,K in st:
           if common and int(f)==common and any(len(v)==common and right(w,I[w[0]])!=right(v,I[v[0]]) for v in s):continue
           L.append((s+(w,),K))
    J=L
 for s,_ in J:
    if parity(sum(s,())).bit_count()!=3:continue
    if H==A4() and det(s):continue
    yield s
def wgt(x):
 return sum(map(abs,x))
def active(Z):
 # each shifted identity has at most 2 labels except for edge families
 def count(i):
    T=[pair(Z[i],z) for z in Z]
    return 2*sum(all(2*d*s[j]>=wgt(s)for s in T)for j in range(3)for d in (1,-1))
 return [count(i)for i in range(len(Z))]
def possible(T,ty):
 return sum(int(x)*a for x,a in zip(ty,active(T)))>=12
if __name__=='__main__':
 ty=sys.argv[1];b=int(sys.argv[2]);n=int(sys.argv[3])
 H=A4()
 S=list(allc(H,ty))
 count=next((i for i,t in enumerate(ty[::-1])if t!=ty[-1]),len(ty))
 last=max(1,len(ty)-count)
 print("tables",len(S),"last",last,file=sys.stderr)
 W=shifts(len(ty)-1,b,last=last,n=n)
 write(H,S,(q for q in W if possible(q,ty)),sys.stdout)
