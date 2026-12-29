from period import *
def walk(v,x,C,do_print):
    L,R=graph(v,x,C)
    assert (M:=maximum(L))
    lab={(A[j],B[j]):j for j in range(24)}
    g=lambda a,b:lab[a[1],b[1]]
    for side in (L,R):
        if do_print:print('degrees',collections.Counter(map(len,side.values())))
    @__import__('functools').lru_cache(None)
    def disp(j):
        return tuple(v[i] for i in G[j])
    def delta(a,b):return disp(g(a,b))
    def visit(P,Y):
        if not Y:
            yield P.copy()
            return
        a=min(Y,key=lambda a:sum(b not in P for b in L[a]))
        for b in L[a]:
            if b in P:continue
            P[b]=a
            yield from visit(P,Y-{a})
            del P[b]
    saved=None
    sums=collections.Counter();zero=0;perfect=0;examples=[]
    for P in visit({},set(L)):
        d=tuple(map(sum,zip(*(delta(a,b) for b,a in P.items()))));sums[d]+=1
        if any(d):continue
        zero+=1
        e=len(set(g(a,b) for b,a in P.items()))
        perfect+=e==24
        t=tuple(g(a,b) for a,b in sorted((a,b) for b,a in P.items()))
        examples.append((e,t))
    print(v,x,C,'all',sum(sums.values()),'winding',len(sums),'zero',zero,'balanced',perfect,'best',max(examples,default=None))
    if do_print:print(sums.most_common(8))
if __name__=='__main__':
    walk((-7,2,2,3),(0,1,2,3),(0,1,2),True)
    walk((-10,3,3,4),(0,1,2,3),(0,2,4),True)
