from bounds import *


def patterns(C, n=12):
    U = adj(C, n)
    Q = [[] for _ in range(n + 1)]
    for v in C:
        Q[v[0]].append(v)

    def extend(t, W, m):
        if t == 6:
            if Q[m]:
                yield [u] + W
            return
        for v in Q[n - u[t]]:
            y = m - v[t ^ 1]
            if y < 0 or not Q[n - v[t]]:
                continue
            if any(
                not 0 <= n - v[j] - w[t] <= n or not Q[n - v[j] - w[t]]
                for j, w in enumerate(W, 2)
                if j != t ^ 1
            ):
                continue
            yield from extend(t + 1, W + [v], y)

    for u in U:
        yield from extend(2, [], n - u[1])


if __name__ == "__main__":
    from math import prod

    m = int(sys.argv[1])
    for a in types(m=0):
        if sum(x > 0 for x in a) != m:
            continue
        n = t = 0
        for L, C in domains(a):
            for W in patterns(C):
                n += 1
                t += prod(len(C[v]) for v in W)
                if n > 100000:
                    break
        if t:
            print(*a, n, t, flush=True)
