"""Check the four external tables cited in PRIOR-ART.md as contributed by 4454aa."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify import read_certificate, verify


def flags(r, half):
    # Sorted barycentric coordinates, multiplied by 12.
    small = [(0,0,0,12), (0,0,6,6), (0,4,4,4), (3,3,3,3)]
    if r == 1:
        yield small
    elif r == 3:
        yield [tuple(12-x for x in reversed(v)) for v in small]
    else:
        assert r == 2
        shared = [(0,0,12,12), (0,6,6,12), (6,6,6,6)]
        if half <= 0:
            yield shared + [(0,8,8,8)]
        if half >= 0:
            yield shared + [(4,4,4,12)]


def check(path):
    verify(path)
    kind, n, poses, atoms = read_certificate(path)
    proper = sum(sign * (-1)**sum(a>b for a,b in combinations(p,2)) == 1
                 for sign, p, _ in poses)
    faces = defaultdict(set)
    total = 0
    for b, order, side in atoms:
        for flag in flags(n*(1 if kind == 'T' else 2)-sum(b), side):
            points = [tuple(12*x + v[order.index(i)] for i,x in enumerate(b)) for v in flag]
            for face in combinations(points,3):
                faces[frozenset(face)].add(total)
            total += 1
    adj = [set() for _ in range(total)]
    for indices in faces.values():
        assert 1 <= len(indices) <= 2
        for i in indices:
            adj[i].update(indices)
    unseen = set(range(total))
    components = 0
    while unseen:
        stack = [unseen.pop()]
        components += 1
        while stack:
            more = adj[stack.pop()] & unseen
            unseen -= more
            stack.extend(more)
    print(path.stem, 'rows',len(atoms), 'flags', total, 'face components',components,
          'proper', proper, 'reversing',len(poses)-proper)
    return len(atoms), total, components


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -B audit/external.py DIRECTORY")
    for name, expected in [('T16',(62,66,14)),('T48',(17,22,8)),('O32',(15,15,7)),('O96',(5,5,4))]:
        result = check(Path(sys.argv[1])/(name+'.json'))
        assert result == expected
