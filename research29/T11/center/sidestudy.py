from side import *
def solvepoints(s,z,m,flag,points=None,inf=False,tie=()):
    if points is not None:points=sorted(points)
    else:points=sorted((i,j,k) for i in range(m+1) for j in range(m+1-i) for k in range(m+1-i-j))
    cls=list(strong(s,z,m,flag,points,inf,tie))
    top=max(abs(t) for r in cls for t in r)
    for j,c in enumerate(cls[-3*len(points):]):c.append(-top-1-j//3)
    with Solver(name='cd19',bootstrap_with=cls) as q:
        act=list(range(top+1,top+1+len(points)))
        q.conf_budget(12000);r=q.solve_limited(assumptions=act)
        if r is not False:return None
        core=q.get_core()
        if len(core)<200:
            for i in core[:]:
                if i not in core:continue
                q.conf_budget(900)
                if q.solve_limited(assumptions=[j for j in core if i!=j]) is False:core=q.get_core()
        return sorted(points[i-top-1] for i in core)
def focus(s,z,m,flag,inf=False,tie=()):
    P=solvepoints(s,z,m,flag,None,inf,tie)
    if not P:return
    for i in range(8):
        W=solvepoints(s,z,m,flag,P,inf,tie)
        if not W or W==P:return P
        P=W
    return P
if __name__=='__main__':
    for f in [1,4,5,6,7]:
        for s,z in [(2,3),(3,4),(3,5),(4,5),(4,7)]:
            t=(0,1,2,3)
            p=focus(s,z,s if f==1 else 6*s,f,False,t)
            print(f,s,z,len(p or []),(p or [])[:9],flush=True)
