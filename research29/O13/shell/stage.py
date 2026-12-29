from bounds import *


def batch(m, k=13):
    N = A = B = 0
    W = Counter()
    for a in types(k, 0):
        if sum(x > 0 for x in a) != m:
            continue
        N += 1
        choices = set()
        for L, C in domains(a):
            for v, X in filtered(C).items():
                choices.update(X)
        if choices:
            A += 1
            B += len(choices)
            W.update(map(len, choices))
            print(*a, len(choices), flush=True)
    print("m", m, "k", k, "sizes", N, "live", A, "labels", B, W)


if __name__ == "__main__":
    for n in range(4, 7):
        batch(n)
