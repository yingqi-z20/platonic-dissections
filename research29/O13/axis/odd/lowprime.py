from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'c2'))
from space import *
from functools import cache
def readtab(src):
 out=[]
 for s in src:
    i,m,n,*v=map(int,s.split());assert i==len(out)
    out.append(tuple(zip(v[::3],v[1::3],v[2::3])))
 return out
def triples(V):
 n=len(V)
 return [(i,j,l,(x+y-z)%13,(a+b)*(p*t+q*u)) for i,(x,a,b) in enumerate(V) if i for j,(y,p,q) in enumerate(V) for l,(z,t,u) in enumerate(V) if (p*t+q*u) and (j or l)]
def add(x,y):
 return tuple(a+b for a,b in zip(x,y))
def guards(V,d,e,t,a,b):
 n=len(V)
 out=[(k,0,0) for k in range(1,n)]
 if d!=e:out.append((e,d,0))
 for k in range(1,n):
    if t[k]==1:out.append((d,k,0))
    if t[k]==3:out.extend([(k,d,0),(e,k,0)])
    if t[k]==5:out.append((k,e,0))
    if a is not None:
       if V[k][1]!=V[k][2]:
          if k!=a:out.append((k,a,0))
          if k!=b:out.append((b,k,0))
       out.append((a,k,b))
    elif t[k]==5:out.append((d,k,e))
 return out
def basis(n):
 return tuple(tuple(int(k==j)for j in range(1,n))for k in range(n))
def direction(x):
 x=unit(x)
 return max(x,negative(x))
def solve(V,d,e,t,prime):
 n=len(t);T=triples(V);H=guards(V,d,e,t,None,None)
 l=(V[d][0]-V[e][0])%13;h=2*V[e][0]%13
 tests=[[z for z in T if z[3]==r]for r in (l,h)]
 seen=set();global visited
 @cache
 def guard(B):
    if len(set(B))!=n:return None
    R={unit(sub(add(B[i],B[l]),B[j]))for i,j,l in H}
    if any(max(z)<=0 or negative(z) in R for z in R):return None
    if not feasible(R):return None
    return R
 def explore(B):
    global visited
    if B in seen:return
    seen.add(B);visited+=1
    R=guard(B)
    if not R:return
    trans={}
    def viable(f):
       if f not in trans:
          if min(f)>=0 or f in R or negative(f) in R:return False
          Y=project(B,f);trans[f]=Y if guard(Y) else None
       return trans[f] is not None
    best=None
    for dst,source in zip([sub(B[d],B[e]),add(B[e],B[e])],tests):
       C=Counter()
       for i,j,k,r,w in source:
          v=direction(sub(sub(add(B[i],B[j]),B[k]),dst));C[v]+=w
       q=C.pop(B[0],0)
       if q>=prime and q%2:continue
       z=q+sum(C.values())
       if z<prime or not C:return
       P=[]
       for v,w in C.most_common():
          if not viable(v):
             z-=w
             if z<prime:return
          else:P.append(v)
       if not P:return
       if best is None or len(P)<len(best):best=P
    if best is None:
       W=Counter();label={}
       for i,j,k,r,w in T:
          x=sub(add(B[i],B[j]),B[k])
          if label.setdefault(x,r)!=r:return
          W[x]+=w
       buckets=[[] for j in range(13)]
       for x in W:buckets[label[x]].append(x)
       pending=[x for x,w in W.items()if w%2 and w<prime]
       pending.sort(key=lambda x:len(buckets[label[x]]))
       for x in pending:
          P=set()
          for y in buckets[label[x]]:
             if x==y:continue
             v=direction(sub(x,y))
             if viable(v):
                P.add(v)
                if best is not None and len(P)>=len(best):break
          if not P:return
          if best is None or len(P)<len(best):best=P
          if len(best)==1:break
       if best is None:
          yield B;return
    for v in best:yield from explore(trans[v])
 yield from explore(basis(n))
visited=0
if __name__=='__main__':
 tables=readtab(open('modp.in'));p=int(sys.argv[1])
 count=Counter()
 for j,s in enumerate(sys.stdin):
    k,_,_,_,d,e,t=s.split();i=int(k);T=tables[i]
    for B in solve(T,int(d),int(e),tuple(map(int,t)),p):
       print(i,d,e,t,len(B[0]),*sum(B,()),flush=True);count[len(B[0])]+=1
    if j%100==0:print(j,count,visited,file=sys.stderr,flush=True)
 print(j+1,count,visited,file=sys.stderr,flush=True)
