"""Independent verification of vertex tables. Only Python's standard library."""
import json
from itertools import permutations, combinations
from math import comb
from pathlib import Path

PERMS = tuple(permutations(range(4)))
BASE = Path(__file__).resolve().parent


def require(test, why):
    if not test:
        raise ValueError(why)


def vector(x, length):
    require(isinstance(x,list) and len(x)==length and
            all(type(i) is int and i>=0 for i in x), 'positive integer vector expected')


def verify(src):
    data = json.loads(src.read_text())
    n,m = data['n'],data['m']
    require(type(m) is int and src.stem=='T'+str(m) and m>0, 'bad number of shares')
    require(type(n) is int and n>=4, 'bad scale')
    require(len(data['A'])==4 and len(data['layers'])==3, 'bad dimensions')
    moves = []
    for a,group in enumerate(data['A']):
        vector(group,len(group))
        require(group==sorted(set(group)), 'duplicate permutation')
        moves.extend((PERMS[j],a) for j in group)
    require(len(moves)==m, 'wrong number of positions')
    proper = sum(sum(a>b for a,b in combinations(p,2))%2 == 0 for p,j in moves)
    total = 0
    for N,layer in enumerate(data['layers'],n-3):
        seen = set()
        for record in layer:
            vector(record,5)
            base, g = record[:4], PERMS[record[4]]
            require(sum(base)==N-1,'bad row')
            for p,a in moves:
                # Directly compute the integer part of p(g(y+f)+e_a)
                # and the order in which its coordinates have increasing fractions.
                q = tuple(p[i] for i in g)
                x = [0,0,0,0]
                for i,b in zip(q,base):
                    x[i] = b
                x[p[a]] += 1
                slot = (tuple(x),q)
                require(slot not in seen, ('double cover',src.name,N,slot))
                seen.add(slot)
        require(len(seen)==24*comb(N+3,3), ('missing cells',src.name,N))
        total += len(seen)
    print(f'PASS T{m} n={n}, d={list(map(len,data["A"]))}, '
          f'proper={proper}, reverse={m-proper}, covered={total}')
    return m


if __name__=='__main__':
    cases = {verify(src) for src in sorted((BASE/'examples').glob('T*.json'))}
    require({8,24,28,36,48,60,72} <= cases, 'missing a case')
