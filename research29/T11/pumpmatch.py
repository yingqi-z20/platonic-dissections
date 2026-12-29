from pump import *
from collections import deque
def motif(e=5):
    D={V}
    P=set()
    by=collections.defaultdict(list)
    for z,u,c,h,h2 in rev(V,e):by[z].append((u,c,h,h2))
    for z,r in by.items():
        if len(r)>1:
            D.add(z)
            for u,c,h,h2 in r:P.add(u)
    return D,P
class Pattern:
    def __init__(self,e,D,P):
        self.e=e
        self.D=D;self.P=P;self.links=[{},{}]
        self.new=[set(),set()]
        for s,Z in enumerate([D,P]):
            for z in Z:
                assert self.base(z)==s
                for j in range((3,8)[s]):
                    y=self.old(s,(z,j))
                    if y[0] not in [P,D][s]:
                        self.new[1-s].add(y);self.links[1-s][y]=None
                for j in range((8,3)[s]):
                    self.new[1-s].add((z,j));self.links[1-s][z,j]=None
    def base(self,u):return int((self.e+color(u))%11 in C)
    def typ(self,u):return self.base(u)^(u in self.D or u in self.P)
    def old(self,s,a):
        u,j=a;c=(self.e+color(u))%11
        if s:
            b=m[c,j];return sub(u,d(ab[b[1],j])),b[1]
        b=inv[c,j];return add(u,d(ab[j,b[1]])),b[1]
    def query(self,s,a):
        if a in self.links[s]:return self.links[s][a]
        return self.old(s,a)
    def options(self,s,a):
        u,j=a
        for k in range((8,3)[s]):
            g=ab[(j,k) if not s else (k,j)]
            z=(sub if s else add)(u,d(g))
            if self.typ(z)!=s:yield z,k
    def augment(self,s,root,limit=1000,want=None):
        Q=[root];last={root:None}
        for i,a in enumerate(Q):
            if i>=limit:return False,len(Q)
            if want and want(a) and i:
                b=None
                while a:
                    c=self.query(s,a);self.links[s][a]=b
                    if b:self.links[1-s][b]=a
                    b=c;a=last[a]
                return True,len(Q)
            for b in self.options(s,a):
                t=self.query(1-s,b)
                if t==None:
                    while a:
                        c=self.query(s,a);self.links[s][a]=b;self.links[1-s][b]=a
                        b=c;a=last[a]
                    return True,len(Q)
                if t not in last:Q.append(t);last[t]=a
        return False,len(Q)
    def free(self,s):
        return sorted(a for a,q in self.links[s].items() if q is None)
    def score(self,budget=500,verbose=False):
        for a in self.free(1):self.augment(1,a,budget)
        if verbose:print('left',list(map(lambda s:len(self.free(s)),[0,1])))
        failed=[[],[]]
        for s in [0,1]:
            for a in self.free(s):
                f,n=self.augment(s,a,budget)
                if not f and n<=budget:failed[s].append((a,n))
        if verbose:
            print('hard',failed)
        return failed
if __name__=='__main__':
    D,P=motif();print(D,P)
    w=Pattern(5,D,P);w.score(verbose=True)
    for j in range(3,11):
        w=Pattern(j,{V},set());print(j,w.score(150))
