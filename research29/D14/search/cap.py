from robust import *
def caps(D=16.5,extra=0.1):
 lo,hi=D-rho,D+extra
 w=int(hi/alpha)+1
 levels=sorted({lo,hi}|{m*alpha+j for m in range(w)for j in range(2*m+1)if lo<m*alpha+j<hi})
 T=list(zip(levels,levels[1:]))
 seen={}
 for I in product(T,repeat=3):
    if max(a for a,b in I)-min(b for a,b in I)>alpha-1-1e-7:continue
    if I>min(I[1:]+I[:1],I[2:]+I[:2]):continue
    V=frozenset(v for v in product(range(w),repeat=3)if sum(v)+(alpha-1)*max(v)<=min(I[i][0]for i in range(3)if v[i]==max(v))+1e-8)
    seen[V]=I
 return seen
def go(D=16.5,budget=1000):
 C=caps(D)
 print(len(C),min(map(len,C)),max(map(len,C)))
 g=family()
 with Solver()as sl:
    t0=monotonic()
    bad=[]
    for i,S in enumerate(C):
       for h in g[len(S)%7]:
         z=solve(sl,S,singleton(),h,budget)
         if z:break
       else:bad.append((i,len(S),z))
       if i%40==0:print(i,len(bad),sl.nodes,round(monotonic()-t0,2),flush=True)
    print('final',len(bad),bad[:30],sl.nodes,round(monotonic()-t0,2),flush=True)
if __name__=='__main__':go(*map(float,sys.argv[1:2]),*map(int,sys.argv[2:]))
def cap_random(D=16.5,budget=2000,iter=3):
 C=caps(D)
 print(len(C),min(map(len,C)),max(map(len,C)))
 g=family()
 with Solver()as sl:
    t0=monotonic()
    bad=[]
    R=random.Random(521)
    for i,S in enumerate(C):
       for _ in range(iter):
         h=R.choice(g[len(S)%7])
         z=solve(sl,S,singleton(),h,budget,1)
         if z:break
       else:bad.append((i,len(S),z))
       if i%40==0:print(i,len(bad),sl.nodes,round(monotonic()-t0,2),flush=True)
    print('final',len(bad),bad[:30],sl.nodes,round(monotonic()-t0,2),flush=True)
