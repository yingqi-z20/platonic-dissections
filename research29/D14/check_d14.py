"""Independent D14 verifier. Python 3.10+, stdlib only, no solver or search code.
Reconstruct target regions from the certificates and enumerate all breakpoints
of every tested half-space, without the generator's dominant-axis shortcuts.
"""
from functools import cmp_to_key
from itertools import product
from pathlib import Path
import json, sys, zlib

HERE=Path(__file__).resolve().parent
GOLD=HERE.parents[1]/'golden'
sys.path[:0]=[str(GOLD/'fourteen'),str(GOLD/'small'),str(GOLD)]
from verify import Z, p, q, one, zero, D, I, dot, check_hull
from check import A, E, G, K, J, geometry, check_library, check_table, pillar
from check_local14 import local

N=100002840
L=38197682
a=p+p-one
unit=Z(20)
al=unit*a
gap=al-unit
width=gap*Z(3)
order=cmp_to_key(lambda x,y:(x-y).sign())
empty='+'
PORTS=('+ +B +4 +8A +49 +17 +68 +38A +46B +467 +168 +457 +456 '
       '-38A -08A +018A +0123 -8A -0A -A -0 -2').split()
EARLY=[t for t in PORTS if t not in ['-38A','-08A']]
def check_constants():
    assert N%420==L%2==0 and N>10**8 and L>38*N//100
    R=(Z(N)*p-Z(L)*(a+Z(2)))*unit
    assert (R-Z(330)).sign()==(Z(332)-R).sign()==1
    assert (Z(330)-al-Z(285)).sign()==1
    assert (Z(330)-al+Z(40)-Z(325)).sign()==1
    assert (Z(285)-width-Z(6)*unit-al).sign()==1
    # Support values in the A basis; every unused inequality is redundant.
    for v in I:
        vv=[dot(v,t) for t in A]
        if v in A:
            assert vv[A.index(v)]==p*a
            assert vv.count(p)==2
        else:
            assert all((t-p).sign()<=0 for t in vv)
    assert a*(p+Z(2))==Z(5)*p and (a+Z(2))*q*q==p
    # Five bins in one coordinate separate every nonzero phase difference.
    for k in (1,2):
        for j in range(-2,3):
            assert ((q*Z(k)-Z(j))*(q*Z(k)-Z(j))*Z(25)-one).sign()>0

def cycle(S):
    return frozenset((y,z,x)for x,y,z in S)

def keycap(S):
    return min(tuple(sorted(V))for V in [S,cycle(S),cycle(cycle(S))])

def all_shapes(kind):
    """Independent exhaustive enumeration in Z[phi] with thresholds scaled by 20."""
    if kind=='cap':
        low,high,dist,dim=Z(330)-al-Z(40),Z(332),gap,3
        upper=high
    else:
        low,high={'start':(Z(285),Z(325)),'slab':(Z(325),al*Z(12)),
                  'center':(al*Z(8)-Z(40),al*Z(10))}[kind]
        dist,dim=width,2
        upper=high+dist
    m=0
    while (upper-al*Z(m)).sign()>0:m+=1
    V=list(product(range(m),range(m),range(m if dim==3 else 2)))
    masks={}
    for k,v in enumerate(V):
        for j in range(dim):
            t=Z(20*sum(v))+Z(v[j])*gap
            if (t-upper).sign()>=0:continue
            if (t-low).sign()<0:t=low
            masks.setdefault(t,[0]*dim)[j]|=1<<k
    levels=sorted(set(masks)|{low,upper},key=order)
    acc=[0]*dim
    bands=[]
    for x,y in zip(levels,levels[1:]):
        acc=[u|v for u,v in zip(acc,masks.get(x,[0]*dim))]
        bands.append(tuple(acc))
    n=len(bands)
    seen=set()
    for ix in product(range(n),repeat=dim):
        i,j=min(ix),max(ix)
        if (levels[i]-high).sign()>=0:continue
        if (levels[j]-levels[i+1]-dist).sign()>=0:continue
        mask=bands[ix[0]][0]&bands[ix[1]][1]
        if dim==3:mask&=bands[ix[2]][2]
        seen.add(mask)
    sets=set()
    for mask in seen:
        S=frozenset(v for k,v in enumerate(V)if (mask>>k)&1)
        if kind=='cap':S=keycap(S)
        if kind=='center':
            P=corner(len(S)%7)
            assert P<=S
            S=S-P
        sets.add(S)
    return sets

def corner(i):
    x,y,z,u,v,w=(0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,0),(1,0,1)
    return set([[],[y],[x,y],[x,y,w],[x,y,z,u],[x,y,z,u,v],[x,y,z,u,v,w]][i])

def long_L():
    out=set()
    for u,v,t in product(range(6,13),range(6,13),range(7)):
        S={(x,y,z)for x,y,z in product(range(u),range(v),range(2))if min(x,y)<2}
        S|={(x+2,y+2,z)for x,y,z in corner(t)}
        out.add(frozenset(S))
    return out

def weight(h):
    return (len(h)-1)*(1 if h.startswith('+') else -1)

def reverse(U,inc,out):
    """Undo the outgoing handoff before undoing the incoming one."""
    def parse(s):
        assert s in PORTS and len(set(s))==len(s)
        return [divmod(int(b,16),2)for b in s[1:]]
    def undo(A,B,add):
        if add:
            assert not A&B
            return A|B
        assert B<=A
        return A-B
    outgoing={(0 if out[0]=='+' else -1,y,z)for y,z in parse(out)}
    T=undo(U,outgoing,out[0]=='+')
    incoming={(u,v,2 if inc[0]=='+' else 1)for u,v in parse(inc)}
    S=undo(T,incoming,inc[0]=='-')
    assert (len(S)+weight(inc)-weight(out))%7==0
    return frozenset(S)

CERT_DIR=HERE
def read(name):
    return json.loads(zlib.decompress((CERT_DIR/(name+'.z')).read_bytes()))

def verify_group(name,tiles):
    expected=long_L() if name=='arms'else all_shapes(name)
    incoming={'cap':[empty],'center':[empty],'start':EARLY}.get(name,PORTS)
    outgoing={'cap':EARLY,'center':[empty]}.get(name,PORTS)
    cert=read(name)
    assert len(cert)==dict(cap=255,start=2720,slab=23826,center=558,arms=7546)[name]
    byinput={s:set()for s in incoming}
    count=0
    target={}
    for key,(shift,out,rows)in cert.items():
        index,inc=key.split()
        assert type(shift)==int and shift in (0,1,2)
        assert name=='cap' or shift==0
        assert out in outgoing and inc in incoming
        U=set()
        for i,x,y,z in rows:
            assert all(type(v)==int for v in (i,x,y,z))and 0<=i<len(tiles)
            for u,v,w in tiles[i]:
                t=x+u,y+v,z+w
                assert t not in U
                U.add(t)
        count+=len(rows)
        assert len(U)==7*len(rows)
        S=reverse(U,inc,out)
        for _ in range((-shift)%3):S=cycle(S)
        if index in target:assert target[index]==S
        else:target[index]=S
        byinput[inc].add(keycap(S)if name=='cap'else S)
    for inc,covered in byinput.items():
        assert covered==expected,(name,inc,len(covered-expected),len(expected-covered))
    assert len(target)*len(incoming)==len(cert)
    print(f'{name:6} {len(expected):4} shapes x {len(incoming):2} inputs, '
          f'{len(cert):5} records, {count:6} tiles, {count*7:7} sites')
    return len(cert),count

def main():
    if not __debug__:raise SystemExit('Assertions must be enabled.')
    check_hull(D,I,5,20)
    check_hull(I,D,3,12)
    check_constants()
    geometry()
    tiles=check_library()
    check_table('pillar',pillar(),tiles)
    local(tiles)
    assert len(PORTS)==22 and len(EARLY)==20
    assert [s for s in PORTS if weight(s)%7==0]==[empty]
    stats=[verify_group(g,tiles)for g in ('cap','start','slab','center','arms')]
    n,m=map(sum,zip(*stats))
    print(f'New certificates verified: {n} records, {m} tiles, {7*m} sites.')
if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cert-dir',type=Path,default=HERE,help='folder with the five D14 zlib certificates')
    CERT_DIR=cli.parse_args().cert_dir
    main()
