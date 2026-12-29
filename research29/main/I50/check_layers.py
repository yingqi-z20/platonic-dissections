"""Check all I50 horizontal covers. No SAT solver, floating point or search."""
from itertools import product
from pathlib import Path
from zlib import decompress
from check_paths import stamps

UPPER = stamps()[1]
FLAT = [tuple((i+j,-j) for i,j,_ in T) for T in UPPER if all(k==0 for i,j,k in T)]
assert len(FLAT)==21
# The first three output options have relative origins. The cap uses absolute coordinates.
PORTS = {0:((-7,-2),(-3,-5)), 1:((-8,-3),(-4,-7)), 3:((-4,-3),(-6,-6)),
         2:((4,9),(8,5))}
COUNTS = ((),(3,3),(2,),(3,),(2,2))
SIGNAL = {3:((0,1,2),(0,1)), 2:((0,1),(1,2,3))}

def signal(kind, residue, side, dx=0, dz=0):
    pts=[]
    for (i,j),c in zip(PORTS[kind],COUNTS[residue]):
        pts.extend((i+x+dx,j-x+dz) for x in SIGNAL[c][side])
    assert len(set(pts))==len(pts)
    return tuple(pts)

def all_inputs(g):
    result=set()
    for kind in PORTS:
        if kind==2:
            if g>11:
                continue
            offsets=(g,)
        else:
            if g<11:
                continue
            offsets=(0,1)
        for residue,dy,dz,change in product(range(5),(-1,0),(0,1),offsets):
            result.add(signal(kind,residue,1,dy-change,dz-change))
    return result

def wedge(m,n):
    return {(i,j) for i in range(m//2+1)
            for j in range(1+min(m-2*i,(n-i)//2))}

def strip(m):
    return {(i,j) for i in range(10) for j in range(1+(m-i)//2)}

def swap(v,h):
    return {(j,i) if h else (i,j) for i,j in v}

def removed(V,L):
    for x in L:
        V.remove(x)

def tile(V,recipe):
    assert len(V)==5*len(recipe)
    order=iter(sorted(V,key=lambda v:(v[0]+v[1],v[0])))
    for ch in recipe:
        i,j=next(x for x in order if x in V)
        n=ord(ch)-65
        assert n in range(len(FLAT))
        removed(V,((i+x,j+y) for x,y in FLAT[n]))
    assert not V

def check():
    for L,H in SIGNAL.values():
        t=tuple(sorted([(0,x,0) for x in L]+[(0,x,1) for x in H]))
        assert t in UPPER
    work={}
    for f in range(2):
        work['R',f]=swap(product(range(10),range(5)),f)
        for n in range(13,23):
            work['S',f,n]=swap(strip(n),f)
    square=set(product(range(11),repeat=2))
    for x,y in product(range(4,8),repeat=2):
        work['B',x,y]=square-{(x,y)}
    expected=set()
    for g in range(10,21):
        for a,b in product(range(-3,3),repeat=2):
            if abs(a-b)>1:continue
            for hole,inc in product(range(1+(g==19)),all_inputs(g)):
                expected.add((g,a,b,hole,inc))
    n=len(expected)
    table=decompress(Path(__file__).with_name('layers.z').read_bytes()).decode().splitlines()
    assert len(table)==n+len(work)
    total=0
    for line in table:
        kind,*data,rec=line.split()
        total+=len(rec)
        v=list(map(int,data))
        if kind!='T':
            tile(work.pop((kind,*v)),rec)
            continue
        g,a,b,hole,c,*xy,out=v
        assert len(xy)==2*c
        inc=tuple(zip(xy[::2],xy[1::2]))
        expected.remove((g,a,b,hole,inc))
        assert out in (0,1,3)
        V=wedge(3*g+a,3*g+b)
        if hole:
            removed(V,square)
        removed(V,((i+g,j+g) for i,j in inc))
        removed(V,((i+g,j+g) for i,j in signal(out,len(V)%5,0)))
        tile(V,rec)
    assert not expected and not work
    print(f'I50: {n:,} layer templates, {len(table)-n} strip, rectangle and box covers,',
          f'{total:,} individual packets verified.')

if __name__=='__main__':
    check()
