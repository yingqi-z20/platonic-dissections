"""Exact coordinate matrix counts for a block of eight and two additional permutations."""
from itertools import permutations,combinations,combinations_with_replacement
G=list(permutations(range(4)))
def parity(p):return sum(x>y for x,y in combinations(p,2))%2
def mul(p,q):return tuple(p[i] for i in q)
def det(D):return sum((-1)**parity(p)*D[0][p[0]]*D[1][p[1]]*D[2][p[2]]*D[3][p[3]] for p in G)
def matrix(p,q):
    return tuple(tuple(int(p[j]==i)+int(q[j]==i) for j in range(4)) for i in range(4))
def conjugate(A,r):return tuple(tuple(A[i][j] for j in r) for i in r)
def diag(A):return tuple(tuple(A[i][j]+int(i==j) for j in range(4)) for i in range(4))
def check():
    involutions={p for p in G if p!=G[0] and mul(p,p)==G[0]}
    tables={tuple(sorted((p,mul(t,p)))) for p in G for t in involutions}
    singular={t for t in tables if not det(diag(matrix(*t)))}
    Q=((2,0,0,0),(0,1,0,1),(0,1,0,1),(0,0,2,0))
    assert {matrix(*t) for t in singular}=={conjugate(Q,r) for r in G}
    print('two-element cosets',len(tables),'singular pairs',len(singular),'conjugacy classes of singular matrices',1)
    full=[diag(matrix(p,q)) for p,q in combinations_with_replacement(G,2)]
    mn=lambda D:min(tuple(sorted(tuple(t[j] for j in p) for t in D)) for p in G)
    from collections import Counter
    counts=Counter(mn(A) for A in full if not det(A))
    print('three arbitrary orientations, first normalized to identity:',len(full))
    for a,n in sorted(counts.items()):print(n,*a)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('use a normal Python build')
    check()
