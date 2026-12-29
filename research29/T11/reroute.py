"""Find alternate matchings of an edge patch by changing one alternating cycle."""
from edgecheck import *
from collections import deque
import random

def find(edge,need,seed=83,attempts=6000):
    rng=random.Random(seed)
    i,j=edge.i,edge.j
    k,l=(t for t in range(4) if t not in (i,j))
    a,b=edge.a,edge.b
    L={}
    R={}
    for p,row in enumerate(edge.rows):
        if row=='.':continue
        x,t=divmod(p,b*11);y,c=divmod(t,11)
        for s,ch in enumerate(row):
            if ch=='-':continue
            g=ord(ch)-65
            d,dc,left,right=D[g]
            q=((x+d[i])*b+y+d[j])*11+(c+dc)%11
            L[3*p+s]=g;R[8*q+right-3]=3*p+s
    options=[[] for _ in range(3*len(edge.rows))]
    groups=[[g for g,(_,_,aa,_) in enumerate(D) if aa==s] for s in range(3)]
    starts=[]
    for u,h in L.items():
        p,s=divmod(u,3);x,t=divmod(p,b*11);y,c=divmod(t,11)
        for g in groups[s]:
            if g==h:continue
            d,dc,_,r=D[g]
            X=x+d[i];Y=y+d[j]
            if not 0<=X<a or not 0<=Y<b:continue
            q=(X*b+Y)*11+(c+dc)%11
            v=R.get(8*q+r-3)
            if v!=None:
                options[u].append((v,g,d[l]-D[L[v]][0][l]))
        if options[u]:starts.append(u)
    print('edge',edge.name,'active arcs',len(L),'movable',len(starts),flush=True)
    out={}
    for it in range(attempts):
        u=rng.choice(starts)
        queue=[u];seen={u:(None,None,0)}
        for v in queue:
            for w,g,delta in options[v]:
                h=seen[v][2]+delta
                if w not in seen:
                    seen[w]=(v,g,h);queue.append(w)
                elif w==u:
                    assert h%11==0
                    f=h//11%11
                    if f in need and f not in out:
                        seq=[(v,g)]
                        cur=v
                        while cur!=u:
                            cur,g,_=seen[cur];seq.append((cur,g))
                        seq.reverse()
                        out[f]=(h//11,seq)
                        print('found shift',h//11,'cycle',len(seq),'attempt',it,flush=True)
            if len(queue)>4000:break
        if len(out)==len(need):break
    return out

def apply(edge,seq):
    targets=set();new=set();changed=set();delta=[0]*4
    for u,g in seq:
        p,s=divmod(u,3);x,t=divmod(p,edge.b*11);y,c=divmod(t,11)
        assert u not in changed and 0<=p<len(edge.rows) and edge.rows[p]!='.'
        changed.add(u);old=ord(edge.rows[p][s])-65
        for label,cells,sign in [(old,targets,-1),(g,new,1)]:
            assert 0<=label<24
            d,dc,aa,r=D[label]
            assert s==aa
            cells.add((x+d[edge.i],y+d[edge.j],(c+dc)%11,r))
            for h in range(4):delta[h]+=sign*d[h]
    assert targets==new and len(changed)==len(targets)
    return delta

def verify(edge,fn):
    data=Path(fn).read_text().splitlines()
    k,l=(t for t in range(4) if t not in (edge.i,edge.j))
    answers=[]
    for line in data:
        f,*r=map(int,line.split())
        assert len(r)%2==0
        seq=list(zip(r[::2],r[1::2]))
        delta=apply(edge,seq)
        assert delta[k]==-11*f and delta[l]==11*f and delta[edge.i]==delta[edge.j]==0
        print(edge.name,len(seq),'arcs','change in displacement',delta)
        answers.append(f)
    return answers

if __name__=='__main__':
    if not __debug__:raise RuntimeError('run without -O')
    for edge in edges():
        need={'03':{9,1},'23':{7}}.get(edge.name)
        if need:
            fn=ROOT/'edges'/(edge.name+'.cycles')
            if '--find' in sys.argv:
                out=find(edge,need)
                assert set(out)==need
                with open(fn,'w') as fp:
                    for f,seq in out.values():print(f,*(x for pair in seq for x in pair),file=fp)
            assert {x%11 for x in verify(edge,fn)}==need
