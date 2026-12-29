from functools import cache
from linear import *
import sympy as sp
from math import lcm
def gens(E):
 W=set()
 for f in E:
    lo=tuple(map(min,zip(*f.keys())))
    z=sorted((add(u,lo,1,-1),x)for u,x in f.items())
    L=lcm(*(x.denominator for u,x in z))
    D=gcd(*(int(x*L)for u,x in z))
    if z[0][1]<0:D=-D
    W.add(tuple((u,int(x*L)//D)for u,x in z))
 ids=sorted({j for f in W for u,x in f for j,y in enumerate(u)if y})
 G=tuple(sorted(tuple((tuple(u[j]for j in ids),x)for u,x in f)for f in W))
 return G,len(ids)
@cache
def solve(G,t):
 if not t:return []
 X=sp.symbols(f'a0:{t+1}')
 ps=[]
 for f in G:
    s=0
    for u,c in f:
        p=c
        for i,e in enumerate(u):
            if e:p*=X[i]**e
        s+=p
    ps.append(s)
 L=sp.groebner(ps,X[:t],order='grevlex',method='buchberger',domain=sp.QQ)
 if any(x.is_monomial for x in L.polys):return None
 L=sp.groebner(ps+[sp.prod(X)-1],X,order='grevlex',method='buchberger',domain=sp.QQ)
 if list(L)==[1]:return None
 return list(L)
import signal
def alarm(*args):raise TimeoutError
signal.signal(signal.SIGALRM,alarm)
if __name__=='__main__':
 C=Counter()
 for i,(k,A,R,n,E,L) in enumerate(possible()):
    G,t=gens(E)
    print(i,k[0],len(A),R,t,len(G),end=' ',flush=True)
    try:
        signal.setitimer(signal.ITIMER_REAL,0.65)
        res=solve(G,t)
    except TimeoutError:
        print("timeout",flush=True);continue
    finally:signal.setitimer(signal.ITIMER_REAL,0)
    if res is None:print('no',flush=True)
    else:
        print('yes',len(res),flush=True)
        C[k]+=1
 print(len(C),sum(C.values()),C)
