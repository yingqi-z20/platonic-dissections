"""Verify a full exact cover or generate the corresponding satisfiability problem."""
from itertools import permutations,combinations
import sys,time
G=list(permutations(range(4)))
M=[[G.index(tuple(p[x] for x in g)) for g in G] for p in G]
def tetra(n):
    for i in range(n+1):
        for j in range(n+1-i):
            for k in range(n+1-i-j):
                yield (n-i-j-k,i,j,k)
def fromline(line):
    data=list(map(int,line.split()))
    return [(tuple(data[j*4:j*4+4]),[k for k in range(24) if data[j+12]>>k&1]) for j in range(3)]
def images(table):
    for g,j in zip(G,range(24)):
        yield [(tuple(w[t] for t in g),M[p][j]) for w,H in table for p in H]
def add(x,y):
    return tuple(a+b for a,b in zip(x,y))
def formula(table,n,m):
    h=sum(table[0][0])
    C=[];rows={}
    for g,F in enumerate(images(table)):
        assert len(F)==11
        if len(set(F))<11:continue
        for t in tetra(min(n-h,m)):
            y=(n-h-sum(t[1:]),*t[1:])
            if min(n-y[0]-v[0] for v,j in F)>m:continue
            C.append((y,g))
            for v,j in F:rows.setdefault((add(y,v),j),[]).append(len(C))
    def rules():
        for row in rows.values():
            for a,b in combinations(row,2):yield [-a,-b]
        for t in tetra(m):
            x=(n-sum(t[1:]),*t[1:])
            for j in range(24):yield rows.get((x,j),[])
    return C,rules()
def test(line,n,m,limit=500):
    from pysat.solvers import Solver
    table=fromline(line)
    C,rules=formula(table,n,m)
    with Solver(name='cd19',bootstrap_with=rules) as s:
        s.conf_budget(limit);r=s.solve_limited()
        if r is True:
            model=s.get_model()
            return [(y,g) for (y,g),z in zip(C,model) if z>0]
        if r is None:return None
        return False
def main():
    t=time.time()
    fn=sys.argv[1]
    with open(fn) as f:lines=f.readlines()
    for z in sys.argv[2:]:
        m=int(z)
        n=-m if m<0 else m+sum(fromline(lines[0])[0][0])
        if m<0:m=n
        nxt=[];unk=0
        for line in lines:
            res=test(line,n,m)
            if res is not False:nxt.append(line)
            if res is None:unk+=1
        print('n,m',n,m,'survive',len(nxt),'unknown',unk,'elapsed',round(time.time()-t,2),flush=True)
        lines=nxt
        if not lines:return
    print(''.join(lines[:12]))
if __name__=='__main__':main()
