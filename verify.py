"""Verify a barycentric dissection directly, with only the Python standard library.

Any map is x -> p x + t, or x -> N*1 - p x + t for sign -1.
p[i] is the destination of coordinate i.  Atoms are stored as [floor, order].
order lists the coordinate indices in increasing order of fractional part.
"""
from collections import Counter
from itertools import permutations
import json
from pathlib import Path
import sys

HOME = Path(__file__).resolve().parent
I = (0, 1, 2, 3)
PERMS = tuple(permutations(I))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def check_vec(u):
    require(type(u) is list and len(u) == 4 and all(type(a) is int for a in u),
            'expected four integers')
    return tuple(u)

def check_perm(p):
    q = check_vec(p)
    require(q in PERMS, f'invalid permutation {q}')
    return q

def read_certificate(path):
    c = json.loads(Path(path).read_text())
    n, kind = c['N'], c['poly']
    require(type(n) is int and n >= 1 and kind in ('T', 'O'), 'domain')
    placements = []
    for sign, dst, offset in c['maps']:
        require(type(sign) is int and abs(sign) == 1, 'map sign')
        t = check_vec(offset)
        require(sum(t) == 0, 'map translation')
        placements.append((sign, check_perm(dst), t))
    require(type(c["k"]) is int and len(placements) == len(set(placements)) == c["k"] > 0, "map count")
    base = []
    for atom in c['prototype']:
        u, q = atom[:2]
        r = (1 if kind == 'T' else 2)*n - sum(u)
        if len(atom) == 3:
            f = atom[2]
            require(type(f) is int and
                    (f in (-1,1) if r == 2 else f == 0), 'bad half-atom')
        else:
            require(len(atom) == 2, 'bad atom')
            f = 0
        base.append((check_vec(u),check_perm(q),f))
    return kind, n, placements, base

def apply(n, pose, atom):
    s, p, t = pose
    b, order, side = atom
    dest = list(t)
    for i, j in enumerate(p):
        dest[j] += b[i] if s == 1 else n-1-b[i]
    rank = tuple(p[i] for i in order)
    return tuple(dest), rank if s == 1 else rank[::-1], s*side

def expected(kind,n):
    total = n if kind == 'T' else 2*n
    for i in range(n):
        for j in range(n):
            for z in range(n):
                for r in (1,2,3):
                    w = total-i-j-z-r
                    if 0 <= w < n:
                        yield (i,j,z,w), r

def verify(path,verbose=True):
    kind,n,maps,base=read_certificate(path)
    require((1,I,(0,0,0,0)) in maps,'use normalized prototype in the target')
    require(kind=='O' or all(s==1 for s,_,_ in maps),'tetrahedral map model')
    wanted = {b:r for b,r in expected(kind,n)}
    used = {b:0 for b in wanted}
    bits = {p:1<<i for i,p in enumerate(PERMS)}
    all_bits = (1<<24)-1
    for a,pose in enumerate(maps):
        for atom in base:
            b,order,side = apply(n,pose,atom)
            require(b in wanted, f'map {a} outside target at {b}')
            mask = bits[order] * (1 if side < 0 else (1<<24 if side > 0 else (1<<24)+1))
            if used[b] & mask:
                raise ValueError(f'map {a} repeats {b}, {order}')
            used[b] |= mask
    require(all(mask==all_bits*((1<<24)+1) for mask in used.values()),'uncovered atom')
    # Independent normalized volume test: octahedral cells have weight four.
    r = n if kind=='T' else 2*n
    profile = Counter(r-sum(b) for b,_,_ in base)
    half = sum(bool(f) for _,_,f in base)
    volume24 = profile[1]+4*profile[2]+profile[3]-2*half
    require(volume24*len(maps)==24*n**3*(1 if kind=='T' else 4),'volume')
    if verbose:
        print(f'PASS {kind}{len(maps):<4} N={n:<3} {len(base):>6} x {len(maps)}'
              f' = {len(base)*len(maps):>7} atoms    layers {profile[1]}/{profile[2]}/{profile[3]}')
    return (kind,len(maps),n,len(base),volume24)

if __name__=='__main__':
    files = list(map(Path,sys.argv[1:])) or sorted((HOME/'certificates').rglob('*.json'))
    require(files,'no certificates')
    results=[verify(path) for path in files]
    print(f'Checked {len(files)} certificates with {sum(row[1]*row[3] for row in results)} images.')
