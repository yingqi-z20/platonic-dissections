"""Check all endpoint data through length 512.  Python 3.9+, C++17."""
import argparse
import collections
import os
from pathlib import Path
import subprocess
import tempfile

BASE = Path(__file__).resolve().parent

def dyadic(a, length):
    # Evaluate by reduction modulo 1+z^h, h a power of two.
    h = 1
    while h < length:
        rem = [0] * h
        for i in a:
            rem[i % h] += 1 if (i//h) % 2 == 0 else -1
        if not any(rem):
            return 2*h
        h *= 2
    return 0

def triples(exe, r, k):
    length = 2*r*k
    result = subprocess.run([exe, str(r), str(k)], capture_output=True,
                            check=True, text=True)
    rr, kk, count, nodes = map(int, result.stderr.split())
    assert (rr, kk) == (r,k)
    seen = set()
    for row in result.stdout.splitlines():
        u,a,b = (tuple(map(int, field.split(','))) for field in row.split())
        assert all(t == tuple(sorted(set(t))) for t in (u,a,b))
        assert len(u) == k and len(a) == len(b) == r
        assert u[0] == a[0] == 0 and set(a).isdisjoint(b)
        for v in a,b:
            out = [i+j for i in u for j in v]
            assert sorted(out+[length-1-i for i in out]) == list(range(length))
        seen.add((u,a,b))
        yield u,a,b
    assert count == len(seen) <= nodes

def main():
    if not __debug__:
        raise SystemExit("Do not disable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--length',type=int,default=512)
    opt = parser.parse_args()
    assert 14 <= opt.length <= 512
    with tempfile.TemporaryDirectory() as tmp:
        exe = str(Path(tmp)/'checkgrid')
        subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3',
                        str(BASE/'search.cpp'),'-o',exe],check=True)
        # Examples from connected/grid.md. Also ensure that they pass the
        # necessary condition rather than forcing an exclusion unconditionally.
        for r,u,a,b in [
            (4,(0,2,7),(0,3,12,15),(1,2,10,16)),
            (11,(0,1,5),(0,2,12,14,25,33,36,42,44,54,56),
             (1,10,18,21,27,29,40,48,51,57,60))
        ]:
            assert (u,a,b) in set(triples(exe,r,len(u)))
            assert dyadic(a+b,2*r*len(u)) == 0
        print("controls 32, 88 OK",flush=True)
        for r in (5,7):
            summary = collections.Counter()
            for k in range(1,1+opt.length//(2*r)):
                n = 2*r*k
                cnt = collections.Counter()
                for u,a,b in triples(exe,r,k):
                    d = dyadic(a+b,n)
                    assert d, (r,k,u,a,b)
                    cnt[d] += 1
                assert cnt and (k!=1 or sum(cnt.values()) == 2**(r-1))
                print(r,k,n,sum(cnt.values()),dict(sorted(cnt.items())),flush=True)
                summary.update(cnt)
            print("total",r,sum(summary.values()),dict(sorted(summary.items())),flush=True)
    print("OK through length",opt.length)

if __name__ == "__main__":
    main()
