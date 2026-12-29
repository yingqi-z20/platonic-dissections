"""Construct finite changes continued by disjoint parallel alternating rays."""
from ray import *
from fixture import *
from functools import lru_cache
def direction(i,j):
    global r,h,axes
    r=tuple(11*((k==j)-(k==i)) for k in range(4))
    h=j;axes=[k for k in range(4) if k!=i and k!=j]
    template.cache_clear()
def mr(x):
    return x[h]%11,x[axes[0]],x[axes[1]]
def orbit(slot):
    u,i=slot
    return (*mr(u),i)
@lru_cache(None)
def template(comp,s):
    S=parts[comp]
    z=r if s==0 else sub(V,r)
    p=rays(S,S[0],{z})[z]
    if s:p=[(sub(u,z),a) for u,a in reversed(p)]
    assert p[0]==(V,S[0]) and p[-1]==(r,S[0])
    assert len(p)==len({(mr(u),a) for u,a in p})+1
    return p[1:]
class Wires(Pattern):
    def __init__(self,*args):
        super().__init__(*args)
        self.rays=[];self.taken=[set(),set()]
    def offer(self,s,v):
        # Current free slot will be followed by a sequence of untouched matched pairs.
        a=self.old(1,v) if s else v
        u,k0=a;e=(self.e+color(u))%11
        if e!=3 or k0 not in (1,2):return
        comp=idx[e,k0];z=template(comp,s)
        first=[(add(u,w),k) for w,(_,k) in z]
        seq=[(t,self.old(0,t)) for t in first]
        if any(orbit(row[0]) in self.taken[0] for row in seq):return
        atop={orbit(t):t[0][h] for t in first}
        for t in itertools.chain(self.links[0],(self.old(1,b) for b in self.links[1] if self.base(b[0]))):
            if t[0] in self.P:continue
            if t[0][h]>=atop.get(orbit(t),10**9):return
        return comp,seq
    def reserve(self,s,v,comp,seq):
        # Forbid each half-line, except its first unmatched endpoint and
        # the distinct opposite endpoint of that pair, in all future searches.
        self.rays.append((s,v,comp,seq))
        for row in seq:
            for k,p in enumerate(row):self.taken[k].add(orbit(p))
    def block(self,s,p):
        if orbit(p) not in self.taken[s]:return False
        for _,_,_,seq in self.rays:
            for row in seq:
                q=row[s]
                if orbit(q)==orbit(p):return p[0][h]>=q[0][h]
        assert False
    def wire(self,s,root,limit,prefer=None):
        Q=[root];last={root:None}
        def trace(a,b):
            while a is not None:
                c=self.query(s,a);self.links[s][a]=b
                if b!=None:self.links[1-s][b]=a
                b=c;a=last[a]
        for i,a in enumerate(Q):
            if i>=limit:return False
            # To attach a ray, the current pair may have been visited on
            # the path. Explicitly check interference on its prefix.
            if a[0] not in self.D|self.P:
                ans=self.offer(s,a)
                if ans and (prefer==None or ans[0]==prefer):
                    comp,seq=ans
                    seen={orbit(row[s]):row[s][0][h] for row in seq}
                    t=a
                    while t is not None and t[0][h]<seen.get(orbit(t),10**9):t=last[t]
                    if t is None:
                        trace(a,None);self.reserve(s,a,comp,seq)
                        return True
            for b in self.options(s,a):
                if self.block(1-s,b):continue
                t=self.query(1-s,b)
                if t is None:
                    if any(z==1-s and q==b for z,q,_,_ in self.rays):continue
                    trace(a,b);return True
                if t not in last:Q.append(t);last[t]=a
        return False
    def make(self,demand=(None,None)):
        for p in self.free(1):
            if self.query(1,p)==None:self.augment(1,p,500)
        jobs=sorted((self.augment(s,p,24)[1],s,p) for s in (0,1) for p in self.free(s) if not any(self.query(1-s,b) is None for b in self.options(s,p)))
        for _,s,p in jobs+[(0,s,p) for s in (0,1) for p in self.free(s)]:
            if self.query(s,p)!=None or any(z==s and q==p for z,q,_,_ in self.rays):continue
            if demand[s]!=None and self.wire(s,p,180,demand[s]):continue
            if not self.wire(s,p,10000):
                print('stuck',s,p,len(self.rays));return False
        self.stats()
        return True
    def stats(self):
        h=collections.Counter((s,i) for s,v,i,seq in self.rays)
        print('rays',len(self.rays),'split',dict(h),'balance',[h[0,i]-h[1,i] for i in (0,1)],'finite',len(self.links[0]),len(self.links[1]))
    def dump(self,path):
        import json
        def edge(a,b):
            g=ab[a[1],b[1]]
            assert add(a[0],d(g))==b[0]
            return [*a[0],g]
        old=[edge(a,self.old(0,a)) for a in set(self.links[0])|{self.old(1,b) for b in self.links[1] if self.base(b[0])} if self.base(a[0])==0]
        old+=[edge((u,i),self.old(0,(u,i))) for u in self.D for i in range(3)]
        addl=[edge(a,b) for a,b in self.links[0].items() if b is not None]
        out=dict(r=r,e=self.e,D=sorted(self.D),P=sorted(self.P),old=sorted(set(tuple(x) for x in old)),new=sorted(addl),rays=[])
        for s,v,i,seq in self.rays:
            ar=[edge(a,b) for a,b in seq]
            links=[(v if j==0 else seq[j-1][s],row[1-s]) for j,row in enumerate(seq)]
            put=[edge(*pair[::1-2*s]) for pair in links]
            out['rays'].append([s,i,ar,put])
        with open(path,'w') as f:json.dump(out,f,separators=(',',':'));print(file=f)
if __name__=='__main__':
    for v in (3,0,1,2):
        direction(v,3-v)
        print('peak',v,flush=True)
        for kind,args in [('add',(4,D4,P4)),('sub',(5,{V},set()))]:
            seen=set()
            for prefs in [(None,None),(0,1),(1,0),(0,0),(1,1)]:
                z=Wires(*args)
                if not z.make(prefs):continue
                k=sum(1-2*s for s,t,i,seq in z.rays if i==0)
                if abs(k) not in (5,6) or k in seen:continue
                seen.add(k)
                z.dump('tmp/p%d%s%d.json'%(v,kind,abs(k)))
                if len(seen)==2:break
