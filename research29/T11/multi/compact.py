"""Store the two or three copies as one row of 24 multiplicities per point."""
import sys
from math import comb
from pathlib import Path
def pack(source,target):
    with open(source) as f:
        N,s,z,m,c=map(int,next(f).split())
        assert (s,z)==(2,3)
        n=comb(N+3,3);t=list(map(int,next(f).split()));assert len(t)==n
        W=[[0]*24 for _ in range(n)]
        for line in f:
            i,g,u=map(int,line.split())
            assert 0<=i<n and 0<=g<24 and 0<u<=c and not W[i][g]
            W[i][g]=u
    with open(target,'w') as out:
        print(N,m,c,file=out)
        for a,seq in zip(t,W):
            assert sum(seq)==3*(m-a)
            print(''.join('.123456789'[v] for v in seq),file=out)
if __name__=='__main__':pack(*sys.argv[1:3])
