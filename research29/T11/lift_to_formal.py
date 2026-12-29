"""Convert sparse dual output to an affine certificate. Does not run an LP."""
from tightwalk import *
from fractions import Fraction as F

def convert(path,n,s,l,out):
    w=get(path,n)
    a=lift(w,s,s+l)
    avg=[F(sum(k),len(k)) for k in zip(*a.values())]
    wt=defaultdict(lambda:[0]*11)
    for line in open(path):
        *x,t,v=map(int,line.split())
        if t<11:wt[tuple(x)][t]+=v
    with open(out,'w') as f:
        for x in sorted(wt):
            c=[]
            for j in range(4):
                r=4*(a[x][j]-avg[j])
                h=(4*x[j]-n-l*r)/s
                assert r.denominator==h.denominator==1
                c.extend([int(h),int(r)])
            assert not sum(c[::2]) and not sum(c[1::2])
            print(*c,*wt[x],file=f)
if __name__=='__main__':
    convert(sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5])
