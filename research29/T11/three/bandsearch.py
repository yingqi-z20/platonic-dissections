"""Search for explicit refuting sets of test sites. Replay uses bands.py only."""
from bands import *
from frontier import Front
from collections import defaultdict
import hashlib,os

class Bank:
    def __init__(self):
        self.tables={};self.count=Counter();self.stats=Counter()
    def test(self,l,c,effort=1):
        D=interval(l,c);g=key(l);entry=g,c
        T=self.tables.setdefault(entry,[])
        for j,s in enumerate(T[:8]):
            z=prove(D,s,0,2000)
            if z:
                T.insert(0,T.pop(j));self.stats['cache']+=1
                return z
        self.count[entry]+=1
        if self.count[entry]>effort:return None
        gr=Grid(D)
        for m in ['base',1,7,(0,1),(1,1)]:
            t=gr.sites(m,450)
            if len(t)>450:continue
            z=prove(D,t,2,750)
            if z:T.insert(0,z[0]);self.stats[str(m)]+=1;return z
        if self.count[entry]<=1 or effort>4:
            f=Front(D);u=f.solve(420,500,0)
            if u:
                z=prove(D,u,2,1000)
                if z:T.insert(0,z[0]);self.stats['front']+=1;return z
        return None
    def close(self,l,c,depth,effort):
        z=self.test(l,c,effort)
        if z:return [(c,z)]
        if not depth:return None
        a=self.close(l,c+'l',depth-1,effort)
        if not a:return None
        b=self.close(l,c+'r',depth-1,effort)
        if not b:return None
        d=self.test(l,c+'e',effort)
        if not d:return None
        return a+b+[(c+'e',d)]
    def seed(self,file,lines):
        with open(file) as f:
            for i,c,nums,p in readpaths(f):
                t=unpack(nums,len(rays(c)))
                G=self.tables.setdefault((key(lines[i]),c),[])
                if t not in G:G.append(t)
    def produce(self,file,target,depth,effort,seed=None):
        lines=Path(file).read_text().splitlines()
        start=time.time();by=Counter()
        if seed:self.seed(seed,lines)
        seq=sorted(range(len(lines)),key=lambda i:key(lines[i]))
        with open(target,'w') as f,open(target+'.todo','w') as left,open(target+'.bank','w') as bank:
            def record(i,c,t,p):
                print('v',i,c,formatpoints(t),file=f)
                for row in p:print(row,file=f)
            prev=None
            for j,i in enumerate(seq):
                l=lines[i]
                if key(l)!=prev:
                    print('begin',j,key(l),by,self.stats,round(time.time()-start,2),flush=True)
                    prev=key(l);f.flush();left.flush()
                r=self.close(l,'o',depth,effort)
                if r:
                    for c,(t,p) in r:record(i,c,t,p)
                    by[len(r)]+=1
                else:print(i,l,file=left);by[0]+=1
                if j%100==0:
                    print('step',j,by,self.stats,round(time.time()-start,2),flush=True);f.flush();left.flush()
            for (k,c),rows in self.tables.items():
                for row in rows:print(repr((k,c,row)),file=bank)
        print('finished',by,self.stats,round(time.time()-start,2),flush=True)
if __name__=='__main__':Bank().produce(*sys.argv[1:3],*map(int,sys.argv[3:5]),*sys.argv[5:])
