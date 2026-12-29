from symbolic import *
from itertools import combinations
def partitions(k):
    for size in range(1,k+1):
        for x in product(range(size),repeat=k):
            if len(set(x))==size:
                yield tuple(tuple(j for j,v in enumerate(x) if v>=i) for i in range(size))
def orders(rays):
    for p in partitions(len(rays)):
        yield cone(rays,p)
def classify(lines):
    from collections import defaultdict
    c=defaultdict(int)
    for l in lines:
        t,H=single(l)
        for r in orders(t):
            c[(r,H)]+=1
    return c

if __name__=='__main__':
    f=sys.argv[1];l=open(f).readlines()
    if sys.argv[2]!='-':l=l[:int(sys.argv[2])]
    cases=classify(l);print('input',len(l),'expanded',len(cases),flush=True)
    for mode in sys.argv[3:]:
        cnt=Counter();left=[];t=time.time();stats=Counter()
        for r,H in cases:
            a,c=solve((r,H),mode)
            cnt[a]+=1
            if a!=False:left.append((r,H));stats[len(r)]+=1
            if sum(cnt.values())%200==0:print(mode,cnt,stats,round(time.time()-t,3),flush=True)
        print('FINAL',mode,cnt,stats,round(time.time()-t,3),flush=True)
        with open(f+'.o'+mode,'w') as file:
            for x in left:print(repr(x),file=file)
        cases=left
        if not cases:break
