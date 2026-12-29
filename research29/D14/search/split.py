from reduce import *
from cap import *
def rotate(S,j):
 return frozenset(x[j:]+x[:j]for x in S)
def grow(S,a):
 h,U=a
 V={(y,z,2 if h>0 else 1)for x,y,z in U}
 if h>0:
    if V<=S:return S-V
 else:
    if not V&S:return S|V
def testcap(sl,S,H,budget=1500,k=5):
 q=len(S)%7
 for j in range(3):
    V=rotate(S,j)
    W=frozenset(x for x in V if x[2]>=2)
    U=V-W
    r=len(W)%7
    if not j:
        for f in H[q][:1]:
           if (z:=solve(sl,V,singleton(),f,budget)):return j,f,z
    for a in family()[r][:k]:
       M=grow(W,a)
       if M is None or not M<=V:continue
       if not (z:=sl.solve(M,budget)):continue
       for f in H[q]:
           if (w:=solve(sl,U,a,f,budget)):
              return j,f,z+w
    for f in H[q][:2]:
       if (z:=solve(sl,V,singleton(),f,budget,1)):return j,f,z
def go1(D=16.5,budget=1000,k=5):
 C=caps(D)
 print(len(C),min(map(len,C)),max(map(len,C)))
 g=fromlog()
 with Solver()as sl:
    t0=monotonic()
    bad=[]
    for i,S in enumerate(C):
       z=testcap(sl,S,g,budget,k)
       if not z:bad.append((i,len(S)))
       if i%40==0:print(i,len(bad),sl.nodes,round(monotonic()-t0,2),flush=True)
    print('final',len(bad),bad[:30],sl.nodes,round(monotonic()-t0,2),flush=True)
if __name__=='__main__':go1(*map(float,sys.argv[1:2]),*map(int,sys.argv[2:]))
