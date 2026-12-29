"""Small label-only check and corollaries for the normalized list."""
from itertools import permutations,combinations
from collections import Counter
from pathlib import Path
import sys
G=tuple(permutations(range(4)))
e=G[0]
def mul(x,y):return tuple(x[i] for i in y)
def parity(x):return sum(a>b for a,b in combinations(x,2))%2
def cosets(H):
    return sorted(set(sum(1<<G.index(mul(g,h)) for g in H) for h in G))
def sub(n):
    for k in combinations(G[1:],n-1):
        H=(e,*k)
        if all(mul(i,j) in H for i in H for j in H):yield H
def main():
    A=[t for t in sub(4) if len({p[0] for p in t})==4]
    C=list(sub(3))
    print('transitive order 4:',len(A),'order 3:',len(C))
    v=sum(1<<k for k,g in enumerate(G) if parity(g)==0)
    f=(1<<24)-1
    total=0
    for U in A:
        for V in A:
            for W in C:
                packets=set(cosets(U)+cosets(V))
                for c in combinations(cosets(W),4):
                    mask=sum(c)
                    for l in combinations(packets,3):
                        if (l[0]|l[1]|l[2]|mask)!=f:continue
                        total+=1
                        assert mask in (v,f^v)
                for k in (1,2,3,5,6,7):assert (24-3*k)%4
    print('half covers',total,'all single parity')
    return {z:(i,any(parity(g) for g in H)) for i,H in enumerate(A) for z in cosets(H)}
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    H=main()
    if len(sys.argv)>1:
        arr=Path(sys.argv[1]).read_text().splitlines()
        out=[];kinds=Counter();dims=Counter()
        for l in arr:
            a,b,c,j,v,*r=map(int,l.split());u,w=r[:4],r[4:]
            if u.count(max(u))>1:continue
            if j:a,b=b,a
            x,i=H[a];y,k=H[b]
            assert not(i and k and x!=y)
            kinds['C4' if i else 'V4','C4' if k else 'V4']+=1
            dims[max(u)+max(w)-2]+=1
            out.append(l)
        print('input',len(arr),'excluded ties',len(arr)-len(out),'remaining',len(out))
        print('four-groups',sorted(kinds.items()),'dimensions',sorted(dims.items()))
        if len(sys.argv)>2:Path(sys.argv[2]).write_text(''.join(l+'\n' for l in out))
