"""Check Hall sets without using a matching, any search code or the exterior."""
from collections import Counter
from itertools import permutations
import sys

W = 146
def types(path):
    # Only the type at each site matters here. joincheck checks the actual darts.
    raw = open(path, 'rb').read().strip()
    k = 0
    result = bytearray(W**3)
    for u in range(len(result)):
        result[u] = raw[k] == 46  # .
        k += 1 if result[u] else 3
    assert k == len(raw)
    return result

partners = [[] for _ in range(11)]
for g in permutations(range(4)):
    a = g.index(g[0] ^ 2) - 1
    sign = sum(x > y for i,x in enumerate(g) for y in g[i+1:]) % 2
    b = 3 + 2*g.index(1) + sign
    d = [(-7,2,2,3)[k] for k in g[1:]]
    partners[a].append((*d,b))
    partners[b].append((*[-z for z in d],a))
assert list(map(len,partners)) == [8]*3+[3]*8

def check(path, sets):
    t = types(path)
    with open(sets) as f:
        for side in (0,1):
            s, m, n, full, r = map(int, next(f).split())
            assert s == side
            S = {int(next(f)) for _ in range(m)}
            assert len(S) == m
            neighbors = set()
            for p in S:
                u,l = divmod(p,11)
                assert 0 <= u < W**3 and t[u] == side == (l >= 3)
                i,j,k = u//(W*W),u//W%W,u%W
                assert max(i,j,k) < W-(7 if side else 3)
                for di,dj,dk,h in partners[l]:
                    x,y,z = i+di,j+dj,k+dk
                    if min(x,y,z) < (0 if side else 2):
                        continue
                    assert max(x,y,z) < W
                    neighbors.add(11*((x*W+y)*W+z)+h)
            enabled = {b for b in neighbors if t[b//11] != side}
            assert len(neighbors) == full and len(enabled) == n
            assert m-n == r >= 0
            mass = Counter(z//11 for z in S | (neighbors-enabled))
            d = r
            changes = 0
            for v in sorted(mass.values(), reverse=True):
                if d <= 0:
                    break
                d -= v
                changes += 1
            assert d <= 0
            print('verified', 'AB'[side], m,n,full,r,changes)
        assert not f.read().strip()

if __name__ == '__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    check(*sys.argv[1:])
