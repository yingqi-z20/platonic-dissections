from testbars import towers
from functools import lru_cache
@lru_cache(None)
def ways(m):
    if (m&mask)==mask:return {m>>n:()}
    i=(m+1)&~m
    A={}
    for k in byfirst[i]:
        if m&k:continue
        for w,L in ways(m|k).items():
            A[w]=(k,)+L
    return A
def go(W,H,S,D):
    global mask,byfirst,n
    n=W*H*S
    mask=(1<<n)-1
    byfirst={1<<i:[]for i in range(n)}
    for k in towers(W,H,S):byfirst[k&-k].append(k)
    front=[{0:None}]
    for t in range(D):
        new={}
        for k in front[-1]:
            for v,h in ways(k).items():new[v]=(k,h)
        print(t+1,len(new),ways.cache_info(),flush=True)
        if not new:break
        front.append(new)
        if 0 in new:
            u=0
            slots=[]
            for m in front[:0:-1]:
                u,L=m[u]
                slots.append(list(L))
            print(slots[::-1])
            break
if __name__=='__main__':
    import sys
    go(*map(int,sys.argv[1:]))
