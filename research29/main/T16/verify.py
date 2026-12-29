"""Check the seven T16 orbit certificates from first principles. Python 3, standard library."""
from collections import Counter
from itertools import permutations, product
from math import comb
from pathlib import Path
import zlib

HERE = Path(__file__).resolve().parent
I = range(4)
S = list(permutations(I))
D = (7, -5, -1, -1)


def require(condition):
    if not condition:
        raise ValueError("invalid T16 construction")


def even(p):
    return sum(p[i] > p[j] for j in I for i in range(j)) % 2 == 0


def compose(p, q):
    return tuple(p[i] for i in q)


def push(p, x):
    return tuple(x[p.index(i)] for i in I)


def labels():
    G = {p for p in S if even(p)}
    K = {p for p in G if compose(p, p) == tuple(I)}
    require(len(G) == 12 and len(K) == 4)
    delta = {}
    for sign in (False, True):
        P = {p for p in S if even(p) == sign}
        cosets = {}
        for i, j in permutations(I, 2):
            (g,) = [p for p in P if p[i] == 0 and p[j] == 1]
            move = tuple(D[k] for k in g)
            require(push(g, move) == D)
            require(delta.setdefault((i ^ j, i), move) == move)
            require({compose(p, g) for p in G} == P)
            C = {compose(p, g) for p in K}
            require(cosets.setdefault(i ^ j, C) == C)
        require(Counter(p for V in cosets.values() for p in V) == Counter(P))
    for p in S:
        # The three types may be renamed when the residue class is permuted.
        types = {}
        for (c, i), v in delta.items():
            h = p[i] ^ p[i ^ c]
            require(types.setdefault(c, h) == h and delta[h, p[i]] == push(p, v))
        require(set(types.values()) == {1, 2, 3})
    return delta


def phase(r, t):
    return tuple((a + t) % 4 for a in r)


def cycle(r):
    return min(phase(r, t) for t in I)


def orbit(r):
    return min(cycle(push(p, r)) for p in S)


def components(n):
    granules = {cycle(r) for r in product(I, repeat=4) if (n - sum(r)) % 4 == 0}
    require(len(granules) == 16)
    return Counter(orbit(r) for r in granules)


def rows(n, key):
    for t in I:
        r = phase(key, t)
        a = (n - sum(r)) // 4
        for w in range(a, -1, -1):
            for x in range(a - w, -1, -1):
                yield t, r, x, a - w - x, w


def verify(n, key, delta, data):
    # For each row fix coordinates 3 and 0, and vary coordinate 2.
    base = {}
    total = 0
    for t, r, x, s, w in rows(n, key):
        base[t, w, x] = total
        total += s + 1
    require(total == len(data))
    hit = bytearray(total)
    count = 0
    idx = -1
    for t, r, x, s, w in rows(n, key):
        a, d = 4*x+r[0], 4*w+r[3]
        prev = (t-1) % 4
        for z in range(s+1):
            idx += 1
            byte = data[idx]
            if byte == 0:
                continue
            require(64 <= byte < 128 and hit[idx] == 0)
            hit[idx] = 1
            count += 1
            b, c = 4*(s-z)+r[1], 4*z+r[2]
            for colour in (1, 2, 3):
                i = byte & 3
                byte >>= 2
                du, dv, dw, dz = delta[colour, i]
                y0, y1, y2, y3 = a+du, b+dv, c+dw, d+dz
                require(min(y0, y1, y2, y3) >= 0 and y0+y1+y2+y3 == n)
                # All entries of delta are -1 modulo 4.
                k = base[prev, y3//4, y0//4] + y2//4
                require(hit[k] == 0)
                hit[k] = 1
    require(idx+1 == total == count*4 and 0 not in hit)
    return total


def main():
    delta = labels()
    require(all(v % 4 == 3 for move in delta.values() for v in move))
    raw = expanded = 0
    for n in (637, 638, 639):
        layer = 0
        for r, copies in sorted(components(n).items()):
            name = str(n)+''.join(map(str, r))
            obj = zlib.decompressobj()
            blob = obj.decompress((HERE / (name+'.z')).read_bytes())
            require(obj.eof and not obj.unused_data)
            size = verify(n, r, delta, blob)
            print(name, 'sites', size, 'stars', size//4, 'cycles', copies, flush=True)
            layer += copies * size
            raw += size
        require(layer == comb(n+3, 3))
        expanded += layer
    print('PASS. Representatives', raw, 'sites. Full layers', expanded,
          'sites,', expanded//4, 'stars,', 24*expanded, 'ordered cells.')


if __name__ == '__main__':
    main()
