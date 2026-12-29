from tree70 import *
from verify import dot,cross
P=[(zero,p,one),(one,zero,p),(p,one,zero)]
Q=[cross(P[i-2],P[i-1])for i in range(3)]
Q=[v if dot(v,P[i]).sign()>0 else neg(v)for i,v in enumerate(Q)]
def flags():
 # normals oriented inward, grouped at each vertex
 for name,N in [('D',list(map(neg,P))),('I',[(-one,-one,-one)])]:
    sets=[Q]
    for i in range(3):
        sets.append([Q[i-2],Q[i-1],N[min(i,len(N)-1)]])
    if name=='D':
        sets.extend([[Q[i],N[i-2],N[i-1]] for i in range(3)])
        sets.append(N)
    yield name,sets

def check(T):
 for name,sets in flags():
   table=[]
   for v in sets:
     work=[s for s in T if any(all(dot(r,diff(j,i)).sign()>=0 for j in s for r in v)for i in s)]
     table.append(len(work))
   print(name,table)
def allpkt(K,J):
 seen=set()
 for m,n,v,H,tail in axes3(K,J):
    S=frozenset(v)
    if S in seen:continue
    seen.add(S)
    yield [tuple((x.a,x.b)for x in t)for t in v]
def incident(K,J):
 T=[]
 for m,n,v,H,tail in axes3(K,J):
    for h in F:
       T.append(tuple((zero,)*3 if i==0 else act(h,x)for i,x in enumerate(v)))
       if len(T)>100000:break
 return set(T)
if __name__=='__main__':
 T=incident((3,4,7,8),(0,1,8))
 print(len(T));check(T)
