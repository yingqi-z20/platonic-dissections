from compatible import *


def filtered(C, n=12):
    U = adj(C, n)
    Q = [[] for _ in range(n + 1)]
    for v in C:
        Q[v[0]].append(v)

    def extend(u, t, W, m):
        if t == 6:
            return bool(Q[m])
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
            if extend(u, t + 1, W + [v], y):
                return True
        return False

    return {u: U[u] for u in U if extend(u, 2, [], n - u[1])}


if __name__ == "__main__":
    N = K = 0
    for a in types():
        V = []
        for L, C in domains(a):
            Z = filtered(C)
            if Z:
                V.extend(X for d in Z.values() for X in d)
        if V:
            print("".join(map(str, a)), len(V), Counter(map(len, V)), flush=True)
            N += 1
            K += len(V)
    print("total", N, K)
