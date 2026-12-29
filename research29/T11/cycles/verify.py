"""Check exact, unbounded full-space and half-space matchings."""
from model import *
from path import testcone,loops
import sys
class Wall:
    def __init__(self,t,i,f,w):
        self.T=t;self.i=i;self.w=w
        text=''.join(Path(f).read_text().split())
        a=0;self.rows={};self.sign={};n=0
        for h in range(w):
            for c in range(t.p):
                isB=text[a]=='.'
                self.sign[h,c]=isB
                u=1 if isB else 3
                row=text[a:a+u];a+=u
                assert all(65<=ord(v)<89 or v in '-.' for v in row)
                J=[ord(v)-65 for v in row if v not in '-.']
                assert len(J)==len(set(J))
                self.rows[h,c]=set(J);n+=len(J)
        assert a==len(text)
        self.size=n
    def selected(self,h,c,g):
        t=self.T
        if h<0 or h+t.D[g][self.i]<0:return False
        if max(h,h+t.D[g][self.i])>=self.w:return g in t.chosen[c]
        return g in self.rows[h,c]
    def isB(self,h,c):
        return self.sign[h,c] if h<self.w else c in self.T.C
    def check(self):
        t=self.T
        reach=max(abs(d[self.i]) for d in t.D)
        assert self.w>=reach
        for h in range(self.w+reach):
            for c in range(t.p):
                assert not self.isB(h,c) or h>=t.s
                uses=[];inner=set()
                for g,d in enumerate(t.D):
                    if self.selected(h,c,g):
                        uses.append(A[g])
                        if max(h,h+d[self.i])<self.w:inner.add(g)
                    if self.selected(h-d[self.i],(c-t.dc[g])%t.p,g):uses.append(3+B[g])
                want=list(range(3,11) if self.isB(h,c) else range(3))
                assert sorted(uses)==want,(self.i,h,c,uses,want)
                if h<self.w:assert self.rows[h,c]==inner
        print('wall',self.i,self.w,self.size,'B',sum(self.sign.values()))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    for c in ['1112','1123','2223']:
        t=Pattern(c)
        print(c,t.test(),testcone(loops(t)))
    for name in sys.argv[1:]:
        code,i,w=Path(name).stem.split('_')
        t=Pattern(code[1:]);t.test()
        Wall(t,int(i),name,int(w)).check()
