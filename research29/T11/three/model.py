"""Two Klein-four cosets and one cyclic three group. Work with A4 labels."""
from itertools import combinations,permutations,product
from functools import lru_cache
from pysat.solvers import Solver
from math import gcd
from time import monotonic
import sys
def parity(g):
    return sum(i>j for i,j in combinations(g,2))%2
G=tuple(g for g in permutations(range(4)) if not parity(g))
# The normal Klein four group has quotient C3, generator (1 2 3).
slot=[(g[1]^g[0])-1 for g in G]
assert all((slot[i]+slot[j])%3==slot[G.index(tuple(g[t] for t in h))] for i,g in enumerate(G) for j,h in enumerate(G))
def tetra(n):
    for i in range(n+1):
        for j in range(n-i+1):
            for k in range(n-i-j+1):
                yield (i,j,k,n-i-j-k)
def canonical(u,t,w,r,q):
    h=sum(u)
    for a,b,d in ((u,t,q),(t,u,-q)):
        if max(a)<h:continue
        for g in permutations(range(4)):
            if a[g[0]]<h:continue
            yield (tuple(b[i] for i in g),tuple(w[i] for i in g),g.index(r),(-d if parity(g) else d)%3)
def params(h):
    u=(h,0,0,0)
    for t in tetra(h):
        if t==u:continue
        for w in tetra(h):
            if w==t or w==u or (max(t)==h and max(w)==h):continue
            if min(t[0],w[0]) or gcd(*t,*w)>1:continue
            for r in range(4):
                for q in range(3):
                    if (t,w,r,q)==min(canonical(u,t,w,r,q)):yield (u,t,w,r,q)
def shifts(args):
    u,t,w,r,q=args
    for g,a in zip(G,slot):
        yield [(tuple(d[k] for k in g),j) for d,j in ((u,a),(t,(a+q)%3),(w,3+g.index(r)))]
def build(args,m,n=None):
    # test a core of radius m at vertex 0, or the full layer n.
    h=sum(args[0])
    if n is None:n=m+2*h
    assert n>=h
    rows={};v={};used=[]
    def push(x,j,z):
        if x not in v:v[x]=len(v)+1
        rows.setdefault((x,j),[]).append(z)
    for g,s in zip(G,shifts(args)):
        if s[0]==s[1] or s[0][0]==s[2][0] or s[1][0]==s[2][0]:continue
        for a,b,c,d in tetra(min(m,n-h)):
            y=(n-h-a-b-c,a,b,c)
            ends=[(tuple(i+j for i,j in zip(y,e)),l) for e,l in s]
            if all(n-x[0]>m for x,j in ends):continue
            used.append((y,g))
            for x,j in ends:push(x,j,len(used))
    for a,b,c,d in tetra(m):
        x=(n-a-b-c,a,b,c)
        if x not in v:v[x]=len(v)+1
    def cnf():
        for x,i in v.items():
            for j in range(7):
                signs=[(1 if j<3 else -1)*i]+[z+len(v) for z in rows.get((x,j),())]
                if n-x[0]<=m:yield signs
                for a,b in combinations(signs,2):yield [-a,-b]
    return cnf(),used,v

def test(args,m,n=None,lim=150,save=None):
    formula,used,v=build(args,m,n)
    with Solver(name='cd19',bootstrap_with=formula) as s:
        s.conf_budget(lim);res=s.solve_limited()
        if save and res:
            with open(save,'w') as f:
                print(n,m,args,file=f)
                for z,(y,g) in zip(s.get_model()[len(v):],used):
                    if z>0:print(*y,G.index(g),file=f)
        return res
def run(h):
    t=monotonic()
    C=list(params(h));print('h',h,len(C),flush=True)
    for m in sorted({0,1,2,h,2*h,3*h,4*h,5*h}):
        R=[]
        for args in C:
            if test(args,m) is not False:R.append(args)
        C=R
        print('radius',m,'kept',len(C),'elapsed',round(monotonic()-t,1),flush=True)
        if not C:break
    for a in C:print('kept',a,flush=True)
if __name__=='__main__':
    for h in map(int,sys.argv[1:]):run(h)
