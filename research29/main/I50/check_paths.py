"""Verify the I50 placements and all packet types, in Z[phi]."""
from itertools import combinations, product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'golden'))
from check_proper import G, V, action, flat
from verify import Z, I, p, q, zero as O, one as E, neg, plus, sub, dot
from check_bars import det

HERE = Path(__file__).resolve().parent
S = q*q
D = Z(2), O, O
ORIGIN = O, O, O
FA = ((O,p,E), (O,p,-E), (p,E,O))
u = (q,O,q)
r = (O,E,-E)
e = (-E,E,O)
w = (E,S,-q)
f = (E,-q,S)
M = ((u,r,f), (e,r,f))
EXT = ((q,q,O), u, (O,q,q))
G = sorted(G)
K = (0,2,4,7,8,10,12,14,16,19,20,22,25,27,29,
     31,33,34,37,39,40,42,44,46,48,51,52,54,56,58)
J = (0,5,9,11,13,15,16,18,22,29,30,37,41,42,44,47,48,50,54,58)
ARM = [
    ((-q-q,S,S),(-q,E,S),(q,-E,-S),(q+q,-S,-S)),
    ((-q,S,E),(O,S,p),(q+q,-S,-S),(p+q*q*q,-S,q*q*q)),
    ((-S,-S,q+q),(-S,q*q*q,p+q*q*q),(S,E,-q),(S,p,O)),
]

def scale(a,x):
    return tuple(a*b for b in x)

def real(x,basis=FA):
    v=ORIGIN
    for a,b in zip(x,basis):
        v=plus(v,scale(a if isinstance(a,Z) else Z(a),b))
    return v

def normalize(points):
    assert len(set(points))==5
    t=min(points,key=flat)
    return frozenset(sub(x,t) for x in points)

def stamps():
    marks=iter(map(int,(HERE/'stamps.txt').read_text().split()))
    result=[]
    for _ in range(2):
        assert next(marks)==42
        t=[tuple(tuple(next(marks) for _ in range(3)) for _ in range(5)) for _ in range(42)]
        assert all(z[0]==(0,0,0) and list(z)==sorted(z) for z in t)
        result.append(t)
    assert list(marks)==[]
    return result

def packets():
    # The omitted group elements in each orbit are checked by equality
    # of disjoint masks whose total cardinality is known.
    assert len(G)==60 and len(set(K))==30 and len(set(J))==20
    full=set(range(60))
    mul=[[G.index(tuple(g[i] for i in h)) for h in G] for g in G]
    inv=[a.index(0) for a in mul]
    def mask(T,h):
        return {mul[t][inv[h]] for t in T}
    A=[mask(K,h) for h in full]
    B=[mask(J,h) for h in full]
    d=[action(g,D) for g in G]
    tips={v:tuple(h for h in full if d[h]==v) for v in V}
    for a,b in tips.values():
        assert A[a]|A[b]==full
    good=[]
    for h in full:
        good.append([v for v,(a,b) in tips.items() if B[h]|B[a]|B[b]==full])
    success=set()
    for h,i in combinations(range(60),2):
        if d[h]==d[i] or A[h]|A[i]!=full:
            continue
        for a,b in product(good[h],good[i]):
            x,y=sub(d[h],a),sub(d[i],b)
            nodes={x,d[h],ORIGIN,d[i],y}
            if len(nodes)!=5:
                continue
            slots={v:[] for v in nodes}
            for point,H in [(x,tips[a]),(y,tips[b]),(ORIGIN,(h,i))]:
                for g in H:
                    slots[point].extend(A[g])
                    slots[plus(point,d[g])].extend(B[g])
            assert all(sorted(m)==list(range(60)) for m in slots.values())
            success.add(normalize(nodes))
    assert len(success)==210
    return success

def inv1(v):
    # Row coordinates in the upper lattice, on input of x,y,z in FA.
    x,y,z=v
    A=(q*(x+y+z)).half()+y+z
    B=(x+y-z).half()
    C=((x+y+z)*p*p).half()
    assert real((A,B,C),M[1])==v
    return A,B,C

def check():
    assert set(FA)<=I and all(dot(a,b)==p for a,b in combinations(FA,2))
    assert plus(f,r)==w and sub(u,scale(p,f))==e
    assert all(real(v) in V for v in (u,r,e,w,f)+EXT)
    types=packets()
    for mat,T in zip(M,stamps()):
        translated=[normalize([real(real(v,mat)) for v in t]) for t in T]
        assert len(set(translated))==42 and set(translated)<=types
    proj=lambda v:tuple(y.b for y in inv1(v))
    assert abs(det(list(map(proj,EXT))))==1
    assert tuple(map(proj,EXT))==((0,1,1),(0,0,1),(1,0,1))
    for a,b,(s,t) in zip(EXT,ARM,((-3,4),(-3,4),(-6,-3))):
        six=b+(ORIGIN,a)
        # The six projected values lie on a circle of length 1.
        # All pairwise gaps, in either direction, exceed 1/7.
        for x,y in combinations(six,2):
            A,B,C=inv1(sub(x,y))
            z=Z(s)*A+Z(t)*C
            while z.sign()<0:
                z=z+E
            while (z-E).sign()>=0:
                z=z-E
            assert (Z(7)*z-E).sign()>0 and (Z(6)-Z(7)*z).sign()>0
        h=[sum(x,O) for x in six]
        assert all((Z(2)+i-j).sign()>=0 for i,j in product(h,repeat=2))
        for last in (ORIGIN,a):
            points=b+(last,)
            assert normalize([real(x) for x in points]) in types
            assert len(set(map(proj,points)))==5
            for _,y,k in points:
                for t in (y,k):
                    assert (E+t).sign()>=0 and (Z(2)-t).sign()>=0
    # All geometric R steps belong to M_1 with Z[phi] coefficients.
    for a,b,c in V:
        v=((q*b-S*a+c).half(), (q*b-S*a-c).half(), q*a)
        assert real(v)==(a,b,c)
        inv1(v)
    print('I50: 30 + 20 rotations, 210 packet types, 42 + 42 lattice templates,',
          '3 external pairs. Labels, coordinates and 7-color separation verified.')

if __name__=='__main__':
    check()
