"""Find switchable pairs of wall type tables via two prescribed fluxes."""
from flux import *
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from itertools import combinations
import time, sys
class Switch:
    def __init__(self,i,W,other,bulk=False,solver='cd19',limit=1):
        self.i=i;self.W=W;self.sl=sl=Solver(name=solver)
        self.t=0
        self.z=[]
        self.bulk=bulk
        self.dist=[]
        def new():
            self.t+=1
            return self.t
        for x in range(W):
            for c in range(11):
                r,s=new(),new();u=new()
                sl.add_clause([r,-s]);sl.add_clause([r,-u]);sl.add_clause([-s,-u]);sl.add_clause([-r,s,u])
                self.z.append((r,s,u))
                self.dist.append(-r if (c<3 if bulk else w.is_b(i,x,c)) else r)
        if limit==1:
            for row in CardEnc.atmost([p[2] for p in self.z],1,top_id=self.t,encoding=EncType.seqcounter).clauses:
                self.t=max(self.t,max(map(abs,row)))
                sl.add_clause(row)
        for stage in range(2):
            rows={}
            for x in range(W):
                for c in range(11):
                    val=self.z[x*11+c][stage]
                    for k in range(11):
                        rows[x,c,k]=[val if k<3 else -val]
            for x in range(-7 if bulk else 0,W+7):
                for c in range(11):
                    for g,(d,t,a,b) in enumerate(D):
                        y=x+d[i];r=(t+c)%11
                        if min(x,y)<0 and not bulk:continue
                        if 0<=x<W and 0<=y<W:
                            f=new()
                            rows[x,c,a].append(f);rows[y,r,3+b].append(f)
                        elif (0<=x<W)!=(0<=y<W):
                            if (other.get((c,a))==g if stage and max(x,y)>=W else g in w.BULK.get(c,())):
                                rows[(x,c,a) if 0<=x<W else (y,r,b+3)].append(None)
            for row in rows.values():
                if None in row:
                    assert row.count(None)==1
                    for r in row:
                        if r:sl.add_clause([-r])
                else:
                    sl.add_clause(row)
                    for a,b in combinations(row,2):sl.add_clause([-a,-b])
        sl.set_phases([-r for r in self.dist])
    def test(self,budget=20000,distance=None):
        sl=self.sl
        if distance!=None:
            for row in CardEnc.atmost(self.dist,distance,top_id=self.t,encoding=EncType.seqcounter).clauses:sl.add_clause(row)
        sl.conf_budget(budget)
        start=time.time();r=sl.solve_limited()
        print(self.i,self.W,self.bulk,distance,r,sl.accum_stats()['conflicts'],round(time.time()-start,2),end=' ',flush=True)
        if r:
            m=sl.get_model()
            s=[divmod(j,11) for j,(a,b,u) in enumerate(self.z) if m[u-1]>0]
            d=[divmod(j,11) for j,v in enumerate(self.dist) if v*m[abs(v)-1]>0]
            print(s,len(d),d,flush=True)
            return s,d
        else:print(flush=True)
def candidates(i):
    return sorted((q for q in enumerate_bulk() if flux(q)[i]==11),key=lambda q:sum(g not in w.BULK[c] for (c,a),g in q.items()))

if __name__=='__main__':
    for i in [1,0]:
        q=candidates(i)[0]
        for W in [16,22,28,36,45]:
            for bulk in (False,True):
                s=Switch(i,W,q,bulk);s.test(12000)
