"""Excludes seven- and fourteen-site components. No data files or SAT libraries."""
import os
import subprocess
import tempfile
from itertools import combinations_with_replacement
from pathlib import Path
from group import X, G, J, P, L, combinations, Counter, defaultdict, lru_cache

HERE = Path(__file__).resolve().parent
R = range(120)

def encode(v):
    z = 0
    for u in v:
        z = (128 * z + u.a) * 128 + u.b
    return z

def mask(Y):
    return sum(1 << i for i in set(Y))

def rep(Y):
    return min(tuple(sorted(g[j] for j in Y)) for g in G)

def images(V, size):
    return [s for s in combinations(V, size) if rep(s) == s]

def check_D_degree():
    V = L[1]
    covers = images(V, 7)
    triples = images(V, 3)
    assert len(covers) == 693 and len(triples) == 15
    for T in triples:
        orbit = {mask(g[i] for i in T) for g in G}
        assert all(any(u & mask(C) == 0 for u in orbit) for C in covers)
    print("D steps: 693 possible seven-element sets, no hits on any of 15 triple orbits")

def needs(C):
    """Fewest additional directions needed to meet every translate of C."""
    orbit = {mask(g[i] for i in C) for g in G}
    table = [100] * 4096
    for w in reversed(range(4096)):
        if all(w & u for u in orbit):
            table[w] = 0
        else:
            table[w] = 1 + min(table[w | (1 << i)] for i in range(12) if not (w >> i & 1))
    return table

def compile_cpp(path, binary):
    subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O3",
                    str(HERE / path), "-o", str(binary)], check=True)

def get_shapes(folder):
    exe = folder / "shape"
    compile_cpp("shape.cpp", exe)
    C = images(L[0], 7)
    assert len(C) == 12
    jobs = []
    for n in (7, 14):
        for j, u in enumerate(C):
            jobs.append((n, 0, j, needs(u)))
        jobs += [(n, 1, -1, []), (n, 2, -1, [])]
    parts = []
    for i, (n, t, j, T) in enumerate(jobs):
        parts.append(" ".join(map(str, [i, n, len(L[t]), 3 + t,
                                         *(encode(X[h]) for h in L[t]), *T])))
    run = subprocess.run([exe], input="\n".join(parts) + "\n",
                         capture_output=True, text=True, check=True)
    output, result = set(), {}
    for line in run.stdout.splitlines():
        op, *data = line.split()
        if op == "+":
            W = tuple(sorted(map(int, data)))
            assert W not in output and W[0] == 0
            output.add(W)
            continue
        assert op == "="
        i, count, total = map(int, data)
        assert i == len(result) and len(output) == total
        key = jobs[i][:3]
        n, t, j = key
        print("shapes", n, "IDR"[t], j, "nodes", count, "survivors", total)
        assert all(len(set(Y)) == n for Y in output)
        if n == 7 or t == 2:
            assert not output
        result[key] = output
        output = set()
    assert not output and len(result) == len(jobs)
    return result

def dirs(W, V):
    return {x: tuple(i for i in V if x + encode(X[i]) in W) for x in W}

def check_D_shapes(result):
    cases = images(L[1], 7)
    shapes = result[14, 1, -1]
    assert len(shapes) == 20
    for W in shapes:
        orbit = {mask(g[i] for i in H) for H in dirs(W, L[1]).values() for g in G}
        assert all(any(u & mask(C) == 0 for u in orbit) for C in cases)
    print("D steps: no common hitting set on any of the 20 shapes")

Istep = [encode(X[i]) for i in L[0]]

def canonical_shape(W):
    adj = dirs(W, L[0])
    assert sorted(map(len, adj.values())) == [3] * 12 + [5] * 2
    def transformed(r, g):
        coords = {r: 0}
        todo = [r]
        for x in todo:
            for i in adj[x]:
                y = x + Istep[i]
                v = coords[x] + Istep[g[i]]
                if y not in coords:
                    coords[y] = v
                    todo.append(y)
                assert coords[y] == v
        assert len(set(coords.values())) == len(W)
        return tuple(sorted(coords.values()))
    return min(transformed(r, g) for r in W if len(adj[r]) == 5 for g in G)

def I_shapes(result):
    cases = defaultdict(set)
    for j in range(12):
        for W in result[14, 0, j]:
            triples = tuple(sorted({rep(H) for H in dirs(W, L[0]).values() if len(H) == 3}))
            cases[triples].add(W)
    assert len(cases) == 2
    for triples, shapes in sorted(cases.items()):
        reps = sorted({canonical_shape(W) for W in shapes})
        assert len(shapes) == 780 and len(reps) == 11 and len(triples) == 2
        print("I steps:", triples, "shapes", len(shapes), "up to isometry", len(reps))
        orbit = {mask(g[i] for i in w) for w in triples for g in G}
        # A multiset is necessary here: two images may coincide.
        choices = [C for C in combinations_with_replacement(L[0], 7)
                   if all(u & mask(C) for u in orbit) and rep(C) == C]
        assert len(choices) == 2
        yield triples, reps, choices


@lru_cache(maxsize=4096)
def local_cover(w, A, B):
    """K and -J have the same local convention. A candidate covers one row per map."""
    rows = [[] for _ in R]
    for h in R:
        if G[J[h]][0] in w:
            for Z in (A, B):
                labels = [P[u][h] for u in Z]
                covered = mask(labels)
                for j in labels:
                    rows[j].append(covered)

    def solve(left):
        if not left:
            return True
        options = None
        bits = left
        while bits:
            i = (bits & -bits).bit_length() - 1
            allowed = [v for v in rows[i] if v & left == v]
            if not allowed:
                return False
            if options is None or len(allowed) < len(options):
                options = allowed
                if len(options) == 1:
                    break
            bits &= bits - 1
        return any(solve(left ^ v) for v in options)

    return solve((1 << 120) - 1)

def orientations(C, triples):
    # T[i] is the fiber of possible maps for entry i of the multiset.
    fibers = [[g for g in R if G[g][0] == i] for i in C]
    forced = []
    for w in triples:
        req = [[] for _ in C]
        for s, g in enumerate(G):
            hits = [i for i, c in enumerate(C) if c in [g[v] for v in w]]
            assert hits
            if len(hits) == 1:
                req[hits[0]].append(s)
        forced.append(req)

    def allowed(maps, marked):
        for req in forced:
            claimed = set()
            for Z, ids in zip(maps, marked):
                # When map u covers a unique label s the source h must be u^-1 s.
                certain = {P[J[u]][s] for u, i in zip(Z, ids) for s in req[i]}
                for u in Z:
                    for h in certain:
                        new = P[u][h]
                        if new in claimed:
                            return False
                        claimed.add(new)
        return True

    answers = []
    for b in (1, 2, 3):
        for B_ids in combinations(range(7), b):
            order = sorted(range(7), key=lambda i: (i in B_ids, -sum(len(q[i]) for q in forced)))
            marked = [[], []]
            maps = [[], []]

            def assign(j):
                if j == 7:
                    A, B = map(tuple, maps)
                    if all(local_cover(w, A, B) for w in triples):
                        answers.append((A, B))
                    return
                i = order[j]
                kind = int(i in B_ids)
                # The two right stabilizers are independent for the local tests.
                # The missing relative twist is restored in labels.cpp.
                choices = fibers[i] if maps[kind] else fibers[i][:1]
                for g in choices:
                    if g in maps[kind]:
                        continue
                    maps[kind].append(g)
                    marked[kind].append(i)
                    if allowed(maps, marked):
                        assign(j+1)
                    marked[kind].pop()
                    maps[kind].pop()

            assign(0)
    print("I steps: multiset", C, "local lists by |J|", dict(Counter(len(b) for a, b in answers)))
    return answers

def check_I(folder, data):
    exe = folder / "labels"
    compile_cpp("labels.cpp", exe)
    for triples, shapes, choices in I_shapes(data):
        lists = [pair for C in choices for pair in orientations(C, triples)]
        assert len(lists) == 410
        rows = [*P, [G[J[h]][0] for h in R], Istep,
                (119, len(shapes), len(lists)), *shapes]
        rows.extend((len(A), *A, *B) for A, B in lists)
        txt = "\n".join(" ".join(map(str, r)) for r in rows)
        run = subprocess.run([exe], input=txt, capture_output=True, text=True, check=True)
        count, nodes = map(int, run.stdout.split())
        assert count == 45100
        print("I steps: ruled out", count, "orientations and shapes in", nodes, "cover nodes")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    with tempfile.TemporaryDirectory() as d:
        check_D_degree()
        data = get_shapes(Path(d))
        check_D_shapes(data)
        check_I(Path(d), data)
        print("PASS: no independent graph with seven or fourteen sites")
