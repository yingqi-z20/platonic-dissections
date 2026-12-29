from shape import *
from itertools import product
import contextlib, io
def possible(U):
    with contextlib.redirect_stdout(io.StringIO()):
        Ys,by=profile(U)
    M=len(Ys)
    print('indices',[tuple(i for i,(_,b) in enumerate(y) for _ in range((b+2)//4)) for y in Ys])
    def match(S,p,l):
        if p==len(l):return True
        for m in l[p]:
            if m not in S and match(S|{m},p+1,l):return True
        return False
    ans=Counter()
    for q in range(1<<M):
        T={i+1 for i in range(M) if q>>i&1}
        F=sorted([[(k,h) for k,h,g in by[x,a] if k in T] for x in U for a in range(3)],key=len)
        if not all(F) or not match(set(),0,F):continue
        s=''.join(str(1 if i+1 in T else 0) for i in range(M))
        A=defaultdict(list)
        for (x,a),t in by.items():
            for k,h,g in t:
                if k in T:A[k,h].append((x,a))
        R=sorted([A[k,h] for k in T for h in range(3,11)],key=len)
        print('forward',s,'reverse',all(R) and match(set(),0,R))
if __name__=='__main__':possible([x for x in get('tmp/small0.txt') if x[2][0]==-16])
