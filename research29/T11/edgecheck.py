"""Verify every incident slot of each finite edge patch, with independently decoded exterior walls."""
from itertools import combinations, permutations
from pathlib import Path
from functools import cache
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'unbounded'))
import check_t11_wall as w
D=[]
for g in permutations(range(4)):
    d=tuple((-7,2,2,3)[k] for k in g)
    a=next(i for i in range(1,4) if (g[i]-g[0])%2==0)-1
    b=2*g.index(1)+sum(g[s]>g[t] for s,t in combinations(range(4),2))%2
    D.append((d,sum(i*v for i,v in enumerate(d))%11,a,b+3))
assert all((d,e,a,b)==(D[i][0],D[i][1],D[i][2],D[i][3]-3) for i,(d,t,a,b) in enumerate(w.DARTS) for e in [t%11])
@cache
def walls():
    w.check_bulk()
    return [w.check_wall(i) for i in range(4)]

class Edge:
    def __init__(self,i,j,pad,fn):
        assert 0<=i<j<=3 and pad>=7
        self.i,self.j=i,j
        self.a=w.WIDTH[i]+pad;self.b=w.WIDTH[j]+pad
        self.name=f'{i}{j}'
        data=''.join(Path(fn).read_text().split())
        self.rows=[]
        p=0
        for x in range(self.a):
            for y in range(self.b):
                for c in range(11):
                    if data[p]=='.':
                        self.rows.append('.')
                        p+=1
                    else:
                        r=data[p:p+3]
                        assert len(r)==3 and all(s=='-' or 'A'<=s<='X' for s in r)
                        for k,s in enumerate(r):
                            if s!='-':
                                d,dc,l,h=D[ord(s)-65]
                                assert k==l and 0<=x+d[i]<self.a and 0<=y+d[j]<self.b
                        self.rows.append(r)
                        p+=3
        assert p==len(data)
    def row(self,x,y,c):
        assert 0<=x<self.a and 0<=y<self.b
        return self.rows[(x*self.b+y)*11+c]
    def selected(self,x,y,c,g):
        d,dc,l,h=D[g]
        u=x+d[self.i];v=y+d[self.j]
        if min(x,y,u,v)<0:return False
        if max(x,u)>=self.a:
            return w.selected(walls(),self.j,y,c,g)
        if max(y,v)>=self.b:
            return w.selected(walls(),self.i,x,c,g)
        s=self.row(x,y,c)
        return s!='.' and s[l]==chr(g+65)
    def verify(self):
        a,b=self.a,self.b
        i,j=self.i,self.j
        mask=[0]*(a*b*11)
        inside=cut0=cut1=0
        for x in range(a+7):
            for y in range(b+7):
                lhere=x<a and y<b
                for g,(d,dc,l,h) in enumerate(D):
                    u,v=x+d[i],y+d[j]
                    rhere=0<=u<a and 0<=v<b
                    if not lhere and not rhere:continue
                    for c in range(11):
                        if not self.selected(x,y,c,g):continue
                        if lhere:
                            p=(x*b+y)*11+c
                            assert not mask[p]&(1<<l)
                            mask[p]|=1<<l
                            if not rhere:
                                assert self.rows[p][l]=='-'
                                cut0+=1
                        if rhere:
                            p=(u*b+v)*11+(c+dc)%11
                            assert not mask[p]&(1<<h)
                            mask[p]|=1<<h
                            if not lhere:cut1+=1
                            else:inside+=1
        for p,s in enumerate(self.rows):assert mask[p]==(2040 if s=='.' else 7),(p,s,mask[p])
        nb=self.rows.count('.')
        assert 3*(len(mask)-nb)-cut0==8*nb-cut1==inside
        print(f'edge {i}{j} box {a}x{b}x11: B {nb} of {len(mask)}, cut {cut0}+{cut1}, verified {inside} arcs',flush=True)

def edges():
    for fn in sorted((ROOT/'edges').glob('*.txt')):
        name,pad=fn.stem.split('_')
        yield Edge(int(name[0]),int(name[1]),int(pad),fn)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('run without -O')
    for e in edges():e.verify()
