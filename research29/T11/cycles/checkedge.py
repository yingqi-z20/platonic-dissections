"""Independent verification around the entire square, including all outside joins."""
from edge import *
class Patch:
    def __init__(self,t,H,i,j,u,w,file):
        self.e=Edge(t,H,i,j,w)
        self.u=u;assert 0<=u<self.e.g
        self.t=t;self.H=H
        self.inner={};self.kind={}
        text=''.join(Path(file).read_text().split())
        pos=0
        for h,r,c in self.e.places(u):
            b=text[pos]=='.'
            self.kind[h,r,c]=b
            n=1 if b else 3
            seq=text[pos:pos+n];pos+=n
            if b:continue
            for k,z in enumerate(seq):
                if z=='-':continue
                g=ord(z)-65
                assert 0<=g<24 and A[g]==k
                D=t.D[g]
                assert min(h+D[i],r+D[j])>=t.s and max(h+D[i],r+D[j])<w
                self.inner[h,r,c,g]=True
        assert len(text)==pos and len(self.kind)==self.e.cells
    def selected(self,h,r,c,g):
        e=self.e;d=self.t.D[g]
        h2,r2=h+d[e.i],r+d[e.j]
        if min(h,r,h2,r2)<0:return False
        if max(h,h2)>=e.w:
            b=self.H[e.j].selected(r,c,g)
            if max(r,r2)>=e.w:assert b==self.H[e.i].selected(h,c,g)
            return b
        if max(r,r2)>=e.w:return self.H[e.i].selected(h,c,g)
        return (h,r,c,g) in self.inner
    def check(self):
        e=self.e;t=self.t
        assert e.w>=e.reach+max(h.w for h in self.H)
        assert all(A[g] in range(3) and B[g] in range(8) for g in range(24))
        for h in range(e.w+e.reach):
            for r in range(e.w+e.reach):
                for c in range(t.p):
                    if e.state(h,r,c)!=self.u:continue
                    if h>=e.w:v=self.H[e.j].isB(r,c)
                    elif r>=e.w:v=self.H[e.i].isB(h,c)
                    else:v=self.kind[h,r,c]
                    if v:assert min(h,r)>=t.s
                    mask=0;hits=0
                    for g,d in enumerate(t.D):
                        if self.selected(h,r,c,g):
                            mask|=1<<A[g];hits+=1
                        if self.selected(h-d[e.i],r-d[e.j],(c-t.dc[g])%t.p,g):
                            mask|=1<<(3+B[g]);hits+=1
                    assert (mask,hits)==((2040,8) if v else (7,3)),(e.i,e.j,self.u,h,r,c,mask,hits)
        print('edge',e.i,e.j,self.u,e.w,e.cells,sum(self.kind.values()),len(self.inner),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    t,H=walls(tag='r')
    t.test()
    for h in H:h.check()
    for f in sys.argv[1:]:
        name=Path(f).name.split('.')[0];ij,u,w=name.split('_')
        i,j=map(int,ij[1:])
        Patch(t,H,i,j,int(u),int(w),f).check()
