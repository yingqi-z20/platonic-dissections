"""Local conditions along a long edge with one free coordinate 0."""
from side import *
def band(s,d,M=25,m=1,flag=4,style='edge'):
    if style=='edge':
        # Keep the common coordinate 1 comparable to 0 through the total bound.
        lo=5*s;hi=lo+M
        P=[(i,j,k) for i in range(lo,hi) for j in range(5*s) for k in range(5*s) if min(j,k)<m]
    else:
        P=[(i,j,k) for i in range(M+1) for j in range(M+1-i) for k in range(M+1-i-j) if min(i,j,k)<m]
    with Solver(name='cd19',bootstrap_with=strong(s,s+d,M,flag,P,style=='infty',(0,1,2,3))) as q:
        q.conf_budget(8000)
        r=q.solve_limited()
        print(s,d,M,m,style,len(P),r,q.accum_stats()['conflicts'],flush=True)
        return r
if __name__=='__main__':
    for s,d in [(3,1),(4,1),(5,2),(5,1)]:
        for style in ('infty','edge'):
            for m in (d,s):
                if band(s,d,13*s if style=='infty' else 10*s,m,4,style) is False:break
