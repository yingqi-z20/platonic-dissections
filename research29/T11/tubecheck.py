"""Cross-check finite apex edges against incident edges obtained from each ray site."""
import sys,contextlib,io,gzip
from itertools import permutations,combinations
from apexcheck import check
from edgecheck import D
from tubes import plan,tables
from pathlib import Path
def checkarms(fn,peak,layer,cut,w):
    assert 0<=peak<4 and layer in plan and cut>=3*w+12 and w>0
    with contextlib.redirect_stdout(io.StringIO()):
        a,b,m,pairs=check(fn)
    assert m>=cut
    P=list(permutations(range(4)))
    finite=set(pairs);prescribed=set()
    other=[j for j in range(4) if j!=peak]
    coord=(peak,*other)
    convert=[P.index(tuple(g[i] for i in coord)) for g in P]
    offsets=[tuple(t[i] for i in other) for t,_,_,_ in D]
    byaxis=[];es=tables(layer)
    for i,j in combinations(other,2):
        k=6-peak-i-j
        e=es[i,j]
        touched=0
        for s in range(w):
            for t in range(w):
                for r in range(cut,m+18):
                    v=[0]*4;v[i]=s;v[j]=t;v[k]=r-s-t;v[peak]=-layer-r
                    local=tuple(v[c] for c in other)
                    color=(plan[layer][0]+sum(q*u for q,u in enumerate(v)))%11
                    slots=[]
                    for g,(d,dc,a0,b0) in enumerate(D):
                        p=convert[g]
                        if e.selected(s,t,color,g):
                            prescribed.add((local,p));slots.append(a0)
                        if min(s-d[i],t-d[j])>=0 and e.selected(s-d[i],t-d[j],(color-dc)%11,g):
                            x=tuple(y-u for y,u in zip(local,offsets[g]))
                            assert min(x)>=0
                            prescribed.add((x,p));slots.append(b0)
                    assert sorted(slots) in (list(range(3)),list(range(3,11)))
                    touched+=1
        byaxis.append(touched)
    A={};B={}
    for x,g in finite|prescribed:
        d,dc,aa,bb=D[g]
        y=tuple(t+u for t,u in zip(x,d[1:]))
        assert min(x)>=0 and min(y)>=2
        assert aa not in A.setdefault(x,set())
        assert bb not in B.setdefault(y,set())
        A[x].add(aa);B[y].add(bb)
        if (x,g) in prescribed and sum(y)<=m+7:assert (x,g) in finite
    assert A.keys().isdisjoint(B.keys())
    print(fn,'v',peak,'N mod11',11-layer,'radius',m,'cut',cut,'width',w,'finite',len(finite),'tube sites',byaxis,'common arcs',len(finite&prescribed),'verified',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    if len(sys.argv)>1:checkarms(sys.argv[1],*map(int,sys.argv[2:]))
    else:
        files=sorted((Path(__file__).resolve().parent/'arms').glob('*.txt.gz'))
        assert len(files)==12
        for i,fn in enumerate(files):
            key,m,cut,w=map(int,fn.name.split('.')[0].split('-'))
            assert key//10==1+i//4 and key%10==i%4 and w==5 and m==cut and 27<=m<=30
            with gzip.open(fn,'rt') as f:assert int(f.readline())==m
            checkarms('arms/'+fn.name,i%4,1+i//4,cut,w)
