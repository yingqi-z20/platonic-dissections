"""Cross-check the finite permutation tables of regular.md."""
from itertools import permutations

G = list(permutations(range(4)))
mul = [[G.index(tuple(i[x] for x in j)) for j in G] for i in G]
H = {0, 2, 6, 8, 12, 14}
V = {0, 7, 16, 23}
K = {0, 7, 17, 22}
assert H == {h for h,g in enumerate(G) if g[3]==3}
assert mul[9][9] == 16 and mul[9][18] == 0
assert mul[6][mul[2][6]]==14 and mul[6][mul[8][6]]==12
assert {mul[6][mul[k][6]] for k in K}==K
for p,q,r,S in ((7,16,23,V), (7,17,22,K)):
    assert S == {0,p,q,r}
    assert {mul[i][j] for i in S for j in S}==S
    assert [G[h][0] for h in (0,p,q,r)]==[0,1,2,3]
    assert all(set(mul[h][i] for i in V)==set(mul[i][h] for i in V) for h in H)

rows = [[0,2,6,8,12,14],[7,10,1,4,5,3],[17,15,16,13,9,11],[22,19,23,21,20,18]]
for h,*rest in zip(*rows):
    assert {h,*rest}=={mul[k][h] for k in K}
    print('column',h,rest)
for s,cycles in [
    (2,[(1,3),(4,5),(7,13),(9,15),(10,16),(11,17),(18,19),(20,22),(21,23)]),
    (8,[(1,9,13),(3,7,15),(4,11,16),(5,10,17),(18,21,22),(19,20,23)])]:
    assert sorted(i for L in cycles for i in L)==sorted(set(range(24))-H)
    assert all(mul[s][i]==j for c in cycles for i,j in zip(c, c[1:]+c[:1]))
    print('cycles',s,cycles)
    print('sH',[(t,mul[s][t]) for t in [0,2,6,14]])
for i in [7,10,16,18,21]:
    print(i,''.join('abcd'[G[i].index(j)] for j in range(4)))
print('PASS')
