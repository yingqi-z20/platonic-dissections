from sample import *
from generate import *
import sys


def fan(L):
    for i, R, S in L:
        for T in orders(len(R)):
            Z = [
                normray(
                    tuple(sum(x[k] for x, u in zip(R, T) if u >= j) for k in range(9))
                )
                for j in range(max(T) + 1)
            ]
            yield i, Z, S


if __name__ == "__main__":
    for i, R, S in fan(records(sys.stdin)):
        save(i, R, S, sys.stdout)
