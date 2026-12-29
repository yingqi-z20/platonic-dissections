"""Initial guess for the full tetrahedron. The graph may change every site."""
from edgecheck import *
def seed():
    for d,t,a,b in D:print(*d,a,b)
    for k in range(4):
        for x in range(120):print(''.join(str(int(w.is_b(k,x,c))) for c in range(11)))
    for e in edges():
        print(e.i,e.j,e.a,e.b)
        print(''.join('1' if row=='.' else '0' for row in e.rows))
if __name__=='__main__':seed()
