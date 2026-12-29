"""Verify mutually disjoint B rays and the extra transverse walk for apex zero."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from pipecheck import G,D,a,b,phase,plus,minus,S,table,before
from collections import Counter
LIFT=[(0,[8,18,15,12,16,1,23,1,23,10]),(1,[7,17,0,17,0,13,19,14,4,20])]
R=(-11,0,0,11)
def verify(file,report=None):
    with open(file) as f:
        tag,w,n,t=map(int,next(f).split())
        assert tag%10==0 and tag//10 in (1,2,3) and w>=108
        q=(1,1,7)[tag//10-1]
        def col(x):return (phase(x)+q)%11
        temp=[]
        for _ in range(n):
            c,g,r,*seq=map(int,next(f).split())
            assert c in (0,1) and 0<=g<24 and all(0<=h<24 for h in seq)
            assert len(seq)==2*r
            temp.append((c,g,seq[::2],seq[1::2]))
        used=set();ports={};stats=Counter();depths=set()
        for _ in range(t):
            i,j,k,l,z=map(int,next(f).split());p=(-i-j-k,i,j,k)
            assert all(0<=u<w for u in p[1:]) and min(i,j)>=35 and 0<=z<n
            assert (i,j,k,l) not in ports
            c,g,old,repeat=temp[z]
            assert l==b[g] and col(p) in (0,1,2)
            x=minus(p,D[g]);first=x;xx=[]
            for s,(e,r) in enumerate(zip(old,repeat)):
                h=r if s else g
                assert a[h]==a[e] and h!=e and plus(x,D[h])==p
                assert b[h]==(b[old[s-1]] if s else l)
                assert (col(x),a[e]) in S[c] and table[col(x),a[e]]==e
                y=plus(x,D[e]);assert min(x[1],x[2],y[1],y[2])>=35 and min(x[3],y[3])>=w
                key=x[1],x[2],x[3]%11,a[e]
                assert key not in used;used.add(key)
                xx.append(x)
                hnext=repeat[(s+1)%len(old)]
                assert b[hnext]==b[e]
                p=y;x=minus(y,D[hnext])
            assert x==plus(first,R) and a[repeat[0]]==a[old[0]] and repeat[0]!=old[0]
            # A reverse alternating walk to get arbitrarily far from both edge walls.
            start,extra=LIFT[c]
            x=xx[start];e=old[start];begin=x
            for r in extra:
                y=plus(x,D[e])
                assert min(x[1],x[2],y[1],y[2])>=35
                assert table[col(x),a[e]]==e
                H=[h for h in range(24) if a[h]==a[r] and b[h]==b[e]]
                h,=H
                assert h!=r
                x=minus(y,D[h]);e=r
                assert (col(x),a[e]) in S[c] and table[col(x),a[e]]==e
            d=minus(x,begin)
            assert d[1]>0 and d[2]>0 and e==old[start] and col(x)==col(begin)
            depths.add((c,d))
            ports[i,j,k,l]=c;stats[c]+=1
        assert not f.read().strip()
    print('templates',n,'terminals',len(ports),'parts',sorted(stats.items()),'matched orbits',len(used),'turns',sorted(depths))
    if report:
        B=[]
        for line in open(report):
            if line.startswith('holes'):
                _,u,e=line.split();u=int(u);e=int(e)
                i,j,k=u//w//w,u//w%w,u%w
                assert 0<=i<w and 0<e<2048 and not e&7
                for l in range(3,11):
                    if e>>l&1:B.append((i,j,k,l))
            else:
                r=line.split();assert r[0]=='vacant' and int(r[2])==len(B)
                A=int(r[1]);assert tag==10*int(r[6])+int(r[8])
        assert len(B)==len(set(B))
        cnt=Counter(ports[b] for b in B if b in ports)
        print('active',sum(cnt.values()),'parts',sorted(cnt.items()),'unserved',A,len(B)-sum(cnt.values()))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions')
    verify(*sys.argv[1:])
