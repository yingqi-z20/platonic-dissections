"""Joint placement search with explicit lists at the first neighbors.

Local variant of unbounded/check_vertex_joint.py. No search budgets.
"""
from functools import lru_cache
from itertools import combinations, islice, product
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
from check_vertex_joint import E, G as FULL_GROUP, inv, mul, reachable, sites_at


def feasible(d, i, labels, radius, *, exclude_t22=False, group=None,
             on_solution=None):
    """Test the indicated apex and enumerate short neighbor lists."""
    G = FULL_GROUP if group is None else group
    INDEX = {g:j for j,g in enumerate(G)}
    order = len(G)
    cap = 4*order // sum(d)
    reps = reachable(d)
    sites = sites_at(i, radius)
    lookup = {x: t for t, x in enumerate(sites)}

    def child(y, k):
        z = list(y)
        z[k] += i != k
        return lookup.get(tuple(z))

    def row(t, g):
        return order*t + INDEX[g] + 1

    with Solver("cadical195") as sat:
        top = order * len(sites)

        def new():
            nonlocal top
            top += 1
            return top

        def cardinality(literals, n, exact=True):
            nonlocal top
            if exact and n == 1 and len(literals) < 16:
                sat.add_clause(literals)
                for x, y in combinations(literals, 2):
                    sat.add_clause([-x, -y])
                return
            encoder = CardEnc.equals if exact else CardEnc.atmost
            cnf = encoder(lits=literals, bound=n, top_id=top,
                          encoding=EncType.seqcounter)
            top = max(top, cnf.nv)
            sat.append_formula(cnf.clauses)

        # A[k][j] means that G[j] belongs to the k-th placement set.
        A = [[new() for g in G] for k in E]

        def member(k, g):
            return A[k][INDEX[g]]

        for n, variables in zip(d, A):
            cardinality(variables, n)
        nonempty = next(k for k in E if d[k])
        sat.add_clause([A[nonempty][0]])  # common left translation
        for g in G:
            sat.add_clause([row(0, g) if g in labels else -row(0, g)])
            sat.add_clause([member(h[i], mul(g, inv(h))) for h in labels])

        # At the three neighbors of the apex there is just one other
        # parent. Enumerate its positive contributors when the list is short.
        for direction in (() if exclude_t22 or group is not None else E):
            if direction == i:
                continue
            missing = order-sum(d[g[direction]] for g in labels)
            t = lookup[tuple(int(j==direction) for j in E)]
            pos = [h for h in G if d[h[i]]]
            def groups():
                for n in range(1+cap):
                    for S in combinations(pos,n):
                        if sum(d[h[i]] for h in S) != missing:
                            continue
                        if all(order-sum(d[h[j]] for h in S) in reps for j in E):
                            yield S
            data=list(islice(groups(),101))
            if len(data)>100:
                continue
            if not data:
                return False
            selectors=[new() for S in data]
            sat.add_clause(selectors)
            for S,z in zip(data, selectors):
                for h in pos:
                    sat.add_clause([-z, row(t,h) if h in S else -row(t,h)])
                for g in G:
                    clause=[member(h[direction], mul(g,inv(h))) for h in labels]
                    clause.extend(member(h[i], mul(g,inv(h))) for h in S)
                    sat.add_clause([-z]+clause)

        @lru_cache(None)
        def disjoint(a, b, g):
            # If this literal is true, A_a and A_b*g must be disjoint.
            if a > b or (a == b and g > inv(g)):
                return disjoint(b, a, inv(g))
            flag = new()
            for t in G:
                x = member(a, t)
                y = member(b, mul(t, inv(g)))
                sat.add_clause([-flag, -x, -y])
                if d[a]+d[b] == order:
                    sat.add_clause([-flag, x, y])
            return flag

        @lru_cache(None)
        def together(g):
            # Two rows of one parent with relative permutation g.
            if g > inv(g):
                return together(inv(g))
            flag = new()
            if ((cap == 2 and mul(g, g) == inv(g)) or
                    any(order-d[k]-d[g[k]] not in reps for k in E)):
                sat.add_clause([-flag])
            else:
                for k in E:
                    sat.add_clause([-flag, disjoint(k, g[k], g)])
            return flag

        for x, y in combinations(G[1:], 2):
            # A triple of pairwise disjoint rows cannot overflow. It may
            # be purely hypothetical, so do not insist on completable deficits.
            if any(d[k]+d[x[k]]+d[y[k]] > order for k in E):
                sat.add_clause([-together(x), -together(y),
                                -together(mul(x, inv(y)))])

        incoming = [[] for x in sites]
        for t, y in enumerate(sites):
            cardinality([row(t, g) for g in G], cap, exact=False)
            for g, h in combinations(G, 2):
                sat.add_clause([-row(t, g), -row(t, h), together(mul(h, inv(g)))])
            for g, k in product(G, E):
                q = child(y, k)
                if q is not None:
                    incoming[q].append((t, g, g[k]))

        # A profile is the number of incoming packets of each of the four
        # types at one child. The zero packet, when present, is ignored.
        bounds = [min(4*cap, order//n) if n else 0 for n in d]
        profiles = [v for v in product(*(range(b+1) for b in bounds))
                    if sum(v) <= 4*cap and sum(a*b for a, b in zip(v, d)) == order]
        for pool in incoming:
            options = [v for v in profiles if sum(v) <= cap*(len(pool)//order)]
            if not options:
                return False
            selectors = [new() for v in options]
            cardinality(selectors, 1)
            for k in E:
                if not d[k]:
                    continue
                terms = [row(t, g) for t, g, a in pool if a == k]
                high = max(v[k] for v in options)
                if not high:
                    for lit in terms:
                        sat.add_clause([-lit])
                    continue
                # For a chosen v exactly high-v[k] padding bits are true.
                padding = []
                for q in range(1, high+1):
                    bit = new()
                    padding.append(bit)
                    for v, selector in zip(options, selectors):
                        sat.add_clause([-selector, bit if v[k] < q else -bit])
                cardinality(terms + padding, high)

            for (t, g, a), (u, h, b) in combinations(pool, 2):
                if t == u:
                    continue
                clause = [-row(t, g), -row(u, h)]
                if order-d[a]-d[b] in reps:
                    clause.append(disjoint(a, b, mul(h, inv(g))))
                sat.add_clause(clause)
        if exclude_t22:
            # Seek a witness that violates one of the invariances.
            assert d == (0,6,8,8) and i == 2
            assert tuple(INDEX[g] for g in labels) == (0,1,15)
            bad = []
            for a,b in ((1,1),(2,2),(3,3),(2,3)):
                H = [g for g in G if (g[2]==2 if a==1 else g[1]^g[2]==3)]
                for g in G:
                    for h in H:
                        t = mul(g,h)
                        if a == b and t == g:
                            continue
                        bit = new()
                        bad.append(bit)
                        sat.add_clause([-bit,member(a,g)])
                        sat.add_clause([-bit,-member(b,t)])
            sat.add_clause(bad)
        if on_solution is None:
            return sat.solve()
        while sat.solve():
            model = set(sat.get_model())
            sets = [[g for g in G if member(a,g) in model] for a in E]
            if on_solution(sets):
                return True
            # Also exclude its common left translations. Keep the initial
            # member of the first nonempty group equal to the identity.
            for t in sets[nonempty]:
                sat.add_clause([-member(a,mul(inv(t),g))
                                for a in E if 0<d[a]<order for g in sets[a]])
        return False
