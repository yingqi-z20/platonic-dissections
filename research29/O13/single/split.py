"""Run selective subdivision stages with reproducible, locally checked records."""
from collections import Counter
from pathlib import Path
from subprocess import run
from triangulate import read,cover,records,save,rank
from time import monotonic
import sys

steps = [
 (4,181,2000,56,82),
 (5,196,6100,80,180),
 (6,178,17800,109,264),
 (8,190,58800,207,705),
 (9,192,121000,221,750),
 (10,185,249000,264,1020),
]


def count(L):
    return len(L),sum(len(S)for i,R,S in L), sorted(Counter(i for i,R,S in L for j in S).items())


def cycle(L, path, option, execute=True, exe='./compact', table='red.out'):
    src=path.with_suffix('.in')
    out=path.with_suffix('.out')
    log=path.with_suffix('.log')
    a,b,c,d,e=option
    if execute:
        with open(src,'w')as inp:
            for i,R,S in L:save(i,R,S,inp)
        with open(src)as inp,open(out,'w')as dst, open(log,'w')as logs:
            run([exe,str(table),*map(str,[a,b,c,0,7504,d,e])],stdin=inp,stdout=dst,stderr=logs,check=True)
    result=[]
    tested=left=0
    with open(src)as inp,open(out)as dst, open(log)as logs:
        it=records(dst)
        for rec,orig,line in zip(records(inp),L,logs,strict=True):
            assert rec==orig
            i,R,S=rec
            j,k,n,m,q,p,t=line.split()
            assert i==int(j) and len(R)==int(k)
            tested+=len(S)
            left+=int(q)
            assert p==f'{left}/{tested}'
            if int(q):
                idx,Y,U=next(it)
                assert (idx,Y)==(i,R) and U==sorted(set(U)) and set(U)<=set(S) and len(U)==int(q)
                result.append((idx,Y,U))
        assert next(it,None)is None
    return result


def main(dim, depth=1, stop=5, execute=True):
    L=read('ad',dim)
    start=monotonic()
    print('input',dim,count(L),flush=True)
    L=list(cover(L,depth))
    print('subdivided',depth,count(L),flush=True)
    for j,option in enumerate(steps[:stop]):
        if not L:break
        path=Path(f'b{dim}{depth}{j}')
        L=cycle(L,path,option,execute)
        print(path,option,count(L),'seconds',round(monotonic()-start,2),flush=True)
    return L
if __name__=='__main__':
    assert __debug__
    main(*map(int,sys.argv[1:]))
