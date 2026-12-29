from pumpmatch import *
from functools import lru_cache
import time
@lru_cache(None)
def templates(e):return tuple(rev(V,e))
def neighbor(z,e):
    for r,q,c,a,b in templates((e+color(z))%11):
        yield add(z,r),add(z,q)
def proposals(e,X):
    common=collections.defaultdict(set)
    for z in X:
        for w,p in neighbor(z,e):
            if w not in X:common[w].add(p)
    return common
def easy(e,D,P,distance):
    b=Pattern(e,D,P)
    for s in [0,1]:
        for a in b.free(s):
            if not any(b.options(s,a)):return None
    for a in b.free(1):b.augment(1,a,distance)
    for s in [0,1]:
        for a in b.free(s):
            f,n=b.augment(s,a,distance)
            if not f and n<=distance:return None
    return b
def score(e,X,Y):
    if len(Y)<len(X)+1:return
    for P in itertools.combinations(sorted(Y),len(X)+1):
        t=easy(e,X,set(P),30)
        if not t:continue
        print('good',e,X,P,flush=True)
        if not any(t.score(1000,True)):
            print('possible',flush=True)
            return True
def search(maxn):
    t=time.time();counts=collections.Counter()
    for e in (4,5,6):
        for z,R in proposals(e,{V}).items():
            if len(R)<2 or color(z)+e>10:continue
            D=frozenset((V,z));door=proposals(e,D)
            for w,Q in door.items():
                if len(Q)<2 and maxn==3:continue
                X=D|{w}
                Y=R|Q
                counts[(3,len(Y))]+=1
                if score(e,X,Y):return
                if maxn<4:continue
                for c,F in proposals(e,X).items():
                    if c<w:continue
                    P=Y|F
                    if len(P)<5:continue
                    counts[(4,len(P))]+=1
                    if score(e,X|{c},P):return
    print(counts,time.time()-t)
if __name__=='__main__':search(int(sys.argv[1]))
