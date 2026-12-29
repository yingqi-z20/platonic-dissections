from tightwalk import *
from fractions import Fraction as F
def profile(file,n):
    w=get(file,n)
    a=lift(w,2,3)
    mean=[F(sum(d),len(d)) for d in zip(*a.values())]
    lower=set();upper=set();by=Counter()
    for x in w:
        X=w[x];d=tuple(u-m for u,m in zip(a[x],mean))
        lower.add((-min(x),-min(k for t,k in zip(x,d) if t==min(x))))
        lower.add((-min(x),-max(k for t,k in zip(x,d) if t==min(x))))
        for i in range(4):lower.add((-x[i],-d[i]))
        if min(x)<2:
            i=x.index(min(x));upper.add((2-x[i],-d[i]))
        for g in G:
            for side,p in [(1,slotA(g)),(-1,slotB(g))]:
                if X[p]>=0 or (side<0 and min(x)<2):continue
                y=image(x,g,2,3,side);h=2 if side>0 else 0
                if min(y)>=h:
                    dd=tuple(u+side*((j==3)-(j==0)) for u,j in zip(d,g))
                    assert dd==tuple(u-m for u,m in zip(a[y],mean))
                    continue
                i=y.index(min(y))
                upper.add((h-y[i],-d[i]-side*((g[i]==3)-(g[i]==0))))
    for cond in [lower,upper]:
        for pol in [1,-1]:
            fn=max if cond==lower else min
            vals=set()
            for t in range(1,100):
                val=fn(cond,key=lambda e:e[0]+e[1]*pol*F(t,100))
                vals.add((val[0],str(val[1])))
            print('sign',pol,sorted(vals))
if __name__=='__main__':profile('tmp/l1_33.txt',33)
