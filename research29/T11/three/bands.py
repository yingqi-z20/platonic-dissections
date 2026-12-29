"""Partition a one-dimensional normalized parameter family by mediants."""
from oneproof import *
from param import key,dimension
import sys
def split(c):
    a=(1,0);b=(0,1)
    assert c[:1]=='o'
    for s in c[1:]:
        p=plus(a,b)
        if s=='l':b=p
        elif s=='r':a=p
        else:raise ValueError('bad interval')
    return a,plus(a,b),b
def rays(code):
    if code.endswith('e'):return (split(code[:-1])[1],)
    a,p,b=split(code)
    return (a,b)
def interval(l,c):
    assert dimension(l)==1
    d=data(l,rays(c));u,a,w=key(l)
    if (u+(a,)).count(0)==1:return d[:2]+(tuple(t*2 for t in d[2]),)
    return d
def paths(codes,depth=0):
    if codes=={''}:return True
    if not codes or depth>30 or 'e' not in codes:return False
    if any(c!='e' and c[:1] not in ('l','r') for c in codes):return False
    return all(paths({c[1:] for c in codes if c.startswith(s)},depth+1) for s in ('l','r'))
def verify(listfile,certificate,rest):
    L=Path(listfile).read_text().splitlines()
    by={};steps=0;most=0;depth=0;count=0
    with open(certificate) as f:
        for i,code,nums,proof in readpaths(f):
            assert 0<=i<len(L)
            d=interval(L[i],code)
            pts=unpack(nums,len(d[2]));n,cs,T=formula_at_points(*d,pts)
            assert code[1:] not in by.setdefault(i,set())
            by[i].add(code[1:]);most=max(most,len(T));depth=max(depth,len(code)-1);count+=1
            rup=RUP(cs(False),n)
            for row in proof:
                assert all(0<abs(z)<=n for z in row)
                assert rup.check(row),(i,code,row)
                if row:rup.add(row)
                steps+=1
            assert not proof[-1]
    for i,c in by.items():assert paths(c),(i,c)
    pending=[l for i,l in enumerate(L) if i not in by]
    Path(rest).write_text(''.join(l+'\n' for l in pending))
    print('input',len(L),'excluded',len(by),'intervals and endpoints',count,'max depth',depth,'max sites',most,'RUP steps',steps,'remaining',len(pending))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions enabled')
    verify(*sys.argv[1:])
