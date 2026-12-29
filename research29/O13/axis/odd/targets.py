from raycheck import *
from io import StringIO
def perms(L,B,T):
 # list of all possible further frequency coincidences for rank two
 n=len(B);represent=set()
 yield B
 if len(B[0])==1:return
 assert len(B[0])==2
 W=[set()for i in range(13)]
 for i,j,k,r,_ in triples(L):W[r].add(sub(add(B[i],B[j]),B[k]))
 for S in W:
    for a,b in product(S,repeat=2):
       if a<=b:continue
       f=direction(sub(a,b));
       if min(f)>=0 or f in represent:continue
       represent.add(f);Y=project(B,f)
       if len(set(Y))==n and min(x for x, in Y[1:])>0:yield Y

def emit(tables,f):
 cache=set();runs=Counter()
 for s in f:
   i,d,e,t,n,*v=s.split()
   i=int(i);n=int(n);V=tables[i]
   B=[tuple(map(int,v[j*n:j*n+n])) for j in range(len(V))]
   for Y in perms(V,B,t):
      if len(Y[0])==1:
        line=" ".join(map(str,(i,d,e,t,1,*sum(Y,()))))
        key,data=next(classify(tables,StringIO(line)))
        runs[key]+=1
        if key!='possible':continue
      else:runs['many']+=1
      L=[(w,Y[k])for k,(x,a,b)in enumerate(V)for w in ([1]*a+[-1]*b)]
      R=tuple(L[:2]+sorted(L[2:]))
      if R in cache:continue
      cache.add(R)
      print(len(cache)-1,len(Y[0]),*(v for a,b in R for v in [a,*b]))
 print(len(cache),runs,file=sys.stderr)
if __name__=='__main__':emit(readtab(open('modp.in')),sys.stdin)
