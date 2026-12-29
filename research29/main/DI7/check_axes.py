"""D7 near threefold and fivefold axes. Python stdlib and C++17 only."""
from collections import defaultdict
from functools import cmp_to_key, lru_cache
from itertools import combinations_with_replacement, combinations
import json
import zlib
from pathlib import Path
import subprocess
import tempfile

from check_clusters import compile_cpp, mask, rep, HERE
from group import X, G, J, P, L, p, one, zero, dot, sortedv

O = (zero,) * 3

def add(x, y):
    return tuple(u+v for u, v in zip(x, y))

def root_form(t, k, dest):
    w = X[L[1-t][0]]
    normals = [X[h] for h in L[t] if dot(w, X[h]) == p + one]
    V = L[k]
    W = tuple(j for j in V if all(dot(X[j], z).sign() <= 0 for z in normals))
    orbit = {mask(g[j] for j in W) for g in G}
    count = 0
    with dest.open("w") as f:
        print(V[0], len(W), *W, file=f)
        for C in combinations_with_replacement(V, 7):
            q = mask(C)
            if all(q & u for u in orbit) and rep(C) == C:
                print(*C, file=f)
                count += 1
    return W, count

def geometry(t, k, radius):
    normals = [X[i] for i in L[t]]
    w = X[L[1-t][0]]
    h = p + one
    h0 = [dot(n, w) for n in normals]
    assert all(a.sign() and (h-a).sign() >= 0 for a in h0)
    V = [X[i] for i in L[k]]

    def compare(x, y):
        a, b, u = x
        l, m, v = y
        return (a*m-l*b).sign() or u-v

    @lru_cache(None)
    def bound(z):
        value = (one, zero, 1)    # +infinity
        for n, a in zip(normals, h0):
            b = dot(n, z)
            if b.sign() > 0:
                threshold = (h-a, b, a.sign())
                if compare(threshold, value) < 0:
                    value = threshold
        return value

    def more(points):
        return points | {y for x in points for v in V if bound(y := add(x,v))[0] != zero}

    points = {O}
    for _ in range(radius):
        points = more(points)
    big = more(points)
    sites = [O] + sortedv(points - {O}) + sortedv(big - points)
    index = {v: i for i, v in enumerate(sites)}
    caps = sorted({bound(v) for v in sites}, key=cmp_to_key(compare))
    rank = {}
    level = 0
    for j, v in enumerate(caps):
        if j and compare(v, caps[j-1]) != 0:
            level += 1
        rank[v] = level
    assert rank[bound(O)] == level
    ranks = [rank[bound(v)] for v in sites]
    adj = [[index.get(add(x, v), -1) for v in V] for x in sites[:len(points)]]
    return len(points), len(sites), level+1, ranks, adj

def write_graph(t, k, radius, path):
    n, m, c, ranks, adj = geometry(t, k, radius)
    with path.open("w") as f:
        print(L[k][0], len(L[k]), file=f)
        print(n, m, c, file=f)
        print(*ranks, file=f)
        for row in adj:
            print(*row, file=f)

def formula(t, k, r, K, B):
    # Positive integers 1..C mean that a point of this class is in the body.
    # Larger variables mean an arrow was selected.
    n, m, c, ranks, adj = geometry(t, k, r)
    yield (c,)
    for i in range(1, c):
        yield (-i, i+1)
    rows = [[] for _ in range(m*120)]

    def arrows():
        off = L[k][0]
        for i, w in enumerate(adj):
            for g in range(120):
                h = G[J[g]][off] - off
                if w[h] >= 0:
                    yield i, g, w[h]
                q = w[len(w)-1-h]
                if q >= n:
                    yield q, g, i

    for l, (i, g, j) in enumerate(arrows(), c+1):
        yield (-l, ranks[i]+1)
        yield (-l, ranks[j]+1)
        for a in K:
            rows[120*i+P[a][g]].append(l)
        for b in B:
            rows[120*j+P[b][g]].append(l)
    for i, row in enumerate(rows):
        if i < n*120:
            yield (*row, -ranks[i//120]-1)
        for a, b in combinations(row, 2):
            yield (-a, -b)

def check_rup(clauses, proof):
    """Check every new clause by contradiction under its negation."""
    known = set()
    initial = []
    occurrence = defaultdict(list)
    for c in clauses:
        assert c
        if len(c) == 1:
            initial.append(c[0])
        for x in c:
            occurrence[x].append(c)

    def propagate(queue, permanent=False):
        added = []
        conflict = False
        for x in queue:
            if x in known:
                continue
            if -x in known:
                conflict = True
                break
            known.add(x)
            added.append(x)
            for row in occurrence[-x]:
                unit = 0
                for v in row:
                    if -v in known:
                        continue
                    if unit or v in known:
                        break
                    unit = v
                else:
                    if not unit:
                        conflict = True
                        break
                    queue.append(unit)
            if conflict:
                break
        if not permanent:
            known.difference_update(added)
        return conflict

    if propagate(initial, True):
        return
    for clause in proof:
        if any(v in known for v in clause):
            continue
        c = tuple(v for v in clause if -v not in known)
        assert c and all(isinstance(v, int) and v for v in c)
        assert propagate([-v for v in c])
        if len(c) == 1:
            if propagate([c[0]], True):
                return
        else:
            for v in c:
                occurrence[v].append(c)
    raise AssertionError("no final contradiction")

def compute(folder, command, source, output):
    with (folder / output).open("w") as f:
        run = subprocess.run(command, cwd=folder, input=source, text=True, stdout=f,
                             stderr=subprocess.PIPE, check=True)
    print(" ".join(command), run.stderr.strip())
    return (folder / output).read_text()

def prepare(folder):
    with (folder / "group.dat").open("w") as f:
        for row in G + P:
            print(*row, file=f)
    for name in ("axis_types", "axis_ring"):
        compile_cpp(name+".cpp", folder/name)

def parse(x):
    return tuple(map(int, x.split(",")))

def initial(folder, k):
    W, ncases = root_form(0, k, folder/"lists.dat")
    assert ncases == (14, 10)[k]
    print("D", "ID"[k], "inward", W, "multisets", ncases)
    lines = compute(folder, ["./axis_types", "lists.dat"], "", "first")
    for r in (1, 2):
        write_graph(0, k, r, folder/"layer.dat")
        lines = compute(folder, ["./axis_ring", "layer.dat", "3000"], lines, "out")
    return {(parse(s),parse(t)) for l in lines.splitlines() for s,t in [l.split()]}

def main():
    proofs = json.loads((HERE / "axis.rup.json").read_text())
    proofs += json.loads(zlib.decompress((HERE / "fivefold.rup.z").read_bytes()))
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        prepare(folder)
        for k in (1, 0):
            live = initial(folder, k)
            print("second layer survivors", len(live))
            for a, b, i, r, proof in proofs:
                if i != k:
                    continue
                check_rup(formula(0, i, r, a, b), proof)
                live.discard((tuple(a),tuple(b)))
                print("RUP", a,b,"radius",r,"lemmas",len(proof))
            if k == 1:
                assert not live
            else:
                assert len(live) == 44
                exported = []
                for A, B in sorted(live):
                    assert len(A) == 6 and len(B) == 1
                    assert sorted(G[g][0] for g in A) == [0,1,5,7,8,9]
                    assert G[B[0]][11] == 0
                    assert all(dot(X[0], X[i]) == -p for i in (1,5,7,8,9))
                    assert A[0] == 0
                    assert all(G[g][1] == 0 for g in A[1:])
                    assert P[B[0]][B[0]] == 0
                    exported.append(",".join(map(str, A+B)))
                assert (HERE / "fivefold.csv").read_text().splitlines() == ["k0,k1,k2,k3,k4,k5,j"] + exported
            print("axis", "ID"[k], "remaining lists", len(live))
    print("PASS: threefold excluded, fivefold requires one pole and its opposite ring")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    main()
