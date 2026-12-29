"""Prepare one wall for the local matching search, including all crossing edges."""
from model import *
import sys
def wall(t,i,w):
    print(*(k for g in range(24) for k in (A[g],B[g]+3)))
    for h in range(w):
        for c in range(t.p):
            adj=[];mask=0
            for g,d in enumerate(t.D):
                v=h+d[i];p=(c+t.dc[g])%t.p
                if v>=w and g in t.chosen[c]:mask|=1<<A[g]
                if h-d[i]>=w and g in t.chosen[(c-t.dc[g])%t.p]:mask|=1<<(3+B[g])
                adj.append(v*t.p+p if t.s<=v<w else -1)
            fixed=int(mask>=8) if mask else (0 if h<t.s else -1)
            print(h,c,-1,-1,fixed,int(c in t.C and h>=t.s),mask,*adj)
if __name__=='__main__':wall(Pattern(sys.argv[1]),*map(int,sys.argv[2:4]))
