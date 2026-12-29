"""Collapse independent choices of input and output coordinates."""
from check import *
def equiv(line):
    table=fromline(line)
    for j,p in enumerate(G):
        idx=0 if table[0][0][p[0]]==sum(table[0][0]) else 1
        if table[idx][0][p[0]]!=sum(table[0][0]):continue
        T=[table[idx],table[idx^1],table[2]]
        off=tuple(w[t] for w,S in T for t in p)
        # First group is normalized to contain identity.
        for f in T[0][1]:
            u=M[f][j]
            k=M[u].index(0)
            yield off+tuple(sum(1<<M[k][M[h][j]] for h in S) for w,S in T)
def reps(lines):
    keys=set()
    for line in lines:
        a=min(equiv(line))
        if a not in keys:
            keys.add(a)
            yield line
if __name__=='__main__':
    for line in reps(sys.stdin):print(line,end='')
