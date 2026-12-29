"""Audit symbolic cell reductions and the remaining 12-by-12 ranks."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from subprocess import run, check_output
import os
import sys

if not __debug__:
    raise RuntimeError('run without -O')

base = Path(__file__).resolve().parent
P = list(permutations(range(4)))
assignments = sorted(set(permutations((1, 1, 7, 13))))
assert len(assignments) == 12
prime = 65537
assert all(prime % j for j in range(2, 257))

def rank(p, q, g, f):
    M = []
    for z in assignments:
        row = [0]*12
        for i, u in zip((0, 1, 2, 3, 3), (0, p, q, g, f)):
            row[assignments.index(tuple(z[j] for j in P[u]))] += z[i]
        M.append(row)
    pivots = 0
    for col in range(12):
        r = next((i for i in range(pivots, 12) if M[i][col] % prime), None)
        if r is None:
            continue
        M[r], M[pivots] = M[pivots], M[r]
        h = pow(M[pivots][col], -1, prime)
        for i in range(pivots+1, 12):
            c = M[i][col]*h % prime
            M[i] = [(a-c*b) % prime for a, b in zip(M[i], M[pivots])]
        pivots += 1
    return pivots

def validate(m, a, p, q, g, f):
    assert 1 <= m <= 15 and a in (2, 3)
    assert all(0 <= j < 24 for j in (p,q,g,f))
    assert P[p][0] == 1 and P[q][0 if a == 3 else 3] == 2 and P[g][0] != 3
    assert (a,p,q) not in ((3,8,12),(2,7,7))
    if m == 8:
        assert a == 3
        r = rank(p,q,g,f)
        assert r >= 11
        return 'rank',r
    assert a == 2
    tips = {P[f][0],P[f][P[g].index(3)]}
    assert tips in ({0,1},{2,3})
    h = p if tips == {0,1} else q
    if m == 15:
        v, w = 0, set()
        for _ in range(4):
            w.add(v)
            v=P[h][v]
        assert len(w) == 4 and v == 0
        return 'four-cycle',h
    assert m in (3,12)
    assert tips.isdisjoint(i for i in range(4) if m & (1<<i))
    if m == 3:
        assert (p,q) in ((6,1),(7,1)) and h == 1
    if m == 12:
        assert (p,q) in ((6,1),(6,7)) and h == 6
    return 'reflection',h

def audit(lines):
    keys = set()
    hits,summary,totals = Counter(),{},Counter()
    kinds = Counter()
    for line in lines:
        tag, *data = line.split()
        t = tuple(map(int, data))
        if tag == 'extra':
            assert t not in keys
            keys.add(t)
            hits[t[:2]] += 1
            kinds[validate(*t)] += 1
        else:
            assert tag == 'summary'
            m,a,n,ct,skip,basic,extra_layers,last,depth=t
            assert (m,a) not in summary
            assert n == (0,40,224,1093,5104)[bin(m).count('1')]
            assert ct==36*18*24 and skip==18*24
            assert min(basic,extra_layers,last)>=0 and basic+extra_layers+last+skip==ct
            assert 0<depth<=160 and (not extra_layers or m in (1,2,4,8))
            summary[m,a]=last
            totals.update(count=ct,skip=skip,basic=basic,extra_layers=extra_layers,last=last)
        print(line)
    assert set(summary)==set(product(range(1,16),(2,3)))
    assert all(hits[k]==v for k,v in summary.items())
    assert len(keys)==172 and kinds['rank',11]==132
    assert sum(v for k,v in kinds.items() if k[0]=='reflection')==16
    assert sum(v for k,v in kinds.items() if k[0]=='four-cycle')==24
    for (tag,num),v in sorted(kinds.items()):
        print('verified',tag,num,v)
    print('totals',*(f'{u}={k}' for u,k in sorted(totals.items())),'PASS')

if __name__ == '__main__':
    if len(sys.argv)==1:
        prog = base/'work'/'flat-sani'
        prog.parent.mkdir(exist_ok=True)
        run([os.environ.get('CXX','c++'),'-std=c++17','-O2','-Wall','-Wextra',
             '-fsanitize=undefined','-fno-sanitize-recover=all',str(base/'flat.cpp'),'-o',str(prog)],check=True)
        lines = check_output([str(prog)], text=True).splitlines()
    else:
        assert len(sys.argv)==2
        lines = [line for line in Path(sys.argv[1]).read_text().splitlines()
                 if line.startswith(('extra ','summary '))]
    audit(lines)
