"""Prescribe a periodic ray in each of the three axis directions at one vertex."""
from itertools import permutations,product
from functools import lru_cache
import sys
from congruences import edges,apply,update,ROOT
from corner import moves,plus
plan={1:(1,'03',-2),2:(1,'03',1),3:(7,'23',-4)}
@lru_cache(3)
def tables(layer):
    _,tag,d=plan[layer]
    r={}
    for e in edges():
        if e.name==tag:
            C={int(s.split()[0]):list(map(int,s.split()[1:])) for s in (ROOT/'edges'/(tag+'.cycles')).read_text().splitlines()}
            t=list(zip(C[d][::2],C[d][1::2]));apply(e,t);e=update(e,t)
        r[e.i,e.j]=e
    return r
class Arms:
    def __init__(self,vertex,layer,cut,width):
        assert 0<=vertex<4 and layer in plan and width>=1 and cut>=3*width+12
        self.v=vertex;self.cut=cut;self.w=width
        self.axes=[vertex]+[j for j in range(4) if j!=vertex]
        self.offset=(plan[layer][0]-vertex*layer)%11
        self.edge=tables(layer)
        self.mv=list(moves(2,3))
        P=list(permutations(range(4)))
        self.relabel=[P.index(tuple(p[self.axes.index(k)] for k in range(4))) for p in P]
    def tube(self,x):
        return sum(x)>=self.cut and sum(t<self.w for t in x)>=2
    def use(self,x,g,a):
        # Axis a is numbered 0..2 in local triples.
        i,j=[k for k in range(3) if k!=a]
        h=self.edge[self.axes[i+1],self.axes[j+1]]
        phase=(self.offset+sum((k-self.v)*d for k,d in zip(self.axes[1:],x)))%11
        return h.selected(x[i],x[j],phase,self.relabel[g])
    def prescribed(self,m):
        # Every fixed edge with either endpoint of radius at most m+10 is included.
        q=set()
        for a in range(3):
            i,j=[t for t in range(3) if t!=a]
            for b,c in product(range(self.w+7),repeat=2):
                for level in range(self.cut-7,m+14):
                    row=[0]*3;row[i]=b;row[j]=c;row[a]=level-b-c
                    if row[a]<0:continue
                    x=tuple(row)
                    for g,(d,_,_) in enumerate(self.mv):
                        y=plus(x,d,1)
                        if min(y)<0 or min(sum(x),sum(y))>m+10:continue
                        if not self.tube(x) and not self.tube(y):continue
                        if self.use(x,g,a):q.add((x,g))
        return q

def trial(args):
    from grow import grow
    v,l,m,c,w,k,budget=map(int,args[:7])
    src,dst=args[7:9]
    A=Arms(v,l,c,w)
    preset=A.prescribed(m)
    print('vertex',v,'layer',l,'offset',A.offset,'m',m,'cut',c,'width',w,'pins',len(preset),flush=True)
    return grow(m,dst,src,k,budget,'cd19',preset=preset)
if __name__=='__main__':trial(sys.argv[1:])
