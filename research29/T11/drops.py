from boards import *
from itertools import product
from collections import Counter
def check(i):
    T=lambda s:w.is_b(i,s[0],s[1])
    def adj(s,a):
        x,c=s
        if a<3:
            return [((x+d[i],(c+dc)%11),r+3) for d,dc,l,r in D if a==l and x+d[i]>=0]
        return [((x-d[i],(c-dc)%11),l) for d,dc,l,r in D if a==r+3 and x>=d[i]]
    def cost(s):
        l=sum(not any(T(t) for t,k in adj(s,a)) for a in range(3))
        r=sum(not any(u!=s and T(u) for u,_ in adj(t,k)) for a in range(3,11) for t,k in adj(s,a) if not T(t))
        return l,r
    p=[(cost(s),s) for s in product(range(w.WIDTH[i]),range(11)) if T(s)]
    print('axis',i,Counter(c[0]+c[1] for c,s in p))
    print([(c,s) for c,s in p if sum(c)==0])
for i in range(4):check(i)
