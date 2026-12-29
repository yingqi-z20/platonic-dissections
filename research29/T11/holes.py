from collections import Counter
from boards import tetra_pts
import sys

def report(N,f):
    data=''.join(open(f).read().split())
    t=Counter();a=Counter();b=Counter();c=Counter();holes=[]
    p=0
    for x in tetra_pts(N):
        y=sorted(x)
        key=tuple(v//10 for v in y[:3])
        if data[p]=='.':
            b[key]+=1
            p+=1
        else:
            a[key]+=1
            h=data[p:p+3].count('?')
            if h:
                holes.append(x)
                t[key]+=h
                c[y[0]]+=h
            p+=3
    assert p==len(data)
    print('N',N,'holes',sum(t.values()),'sites',len(holes),'by min',sorted(c.items()))
    print('by 3-smallest',t.most_common(15))
    print('corners',Counter((N-max(x))//10 for x in holes))
    print('first',holes[:6])
if __name__=='__main__':report(int(sys.argv[1]),sys.argv[2])
