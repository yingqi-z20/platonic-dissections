from shape2 import *
def hall(R):
    A={}
    good=False
    def put(p):
        if p in seen:return False
        seen.add(p)
        for u in R[p]:
            if u not in A or put(A[u]):
                A[u]=p
                return True
        return False
    for p in sorted(R,key=lambda p:len(R[p])):
        seen=set()
        if not put(p):return seen
def rows(U,forward):
    with contextlib.redirect_stdout(io.StringIO()):Ys,by=profile(U)
    yt=lambda y:''.join(map(str,[next(i for i,(a,b) in enumerate(y) if a<0),*(i for i,(_,b) in enumerate(y) for _ in range((b+2)//4))]))
    def source(x,a):
        if x in U:
            j=next(i for i,(a,b) in enumerate(x) if a<0)
            i=next(i for i,(a,b) in enumerate(x) if a>0)
            return ('P' if x[j][1]==-2 else 'Q')+str(j)+str(i)+':'+str(a+1)
        return ''.join(str((b+2)//4) for a,b in x)+':'+str(a+1)
    R=defaultdict(list)
    for (x,a),h in by.items():
        for i,b,g in h:
            L=source(x,a);u=yt(Ys[i-1]);d=u+':'+str((b-3)//2)+('+' if b%2 else '-')
            if forward and x in U:
                if u!='201':R[L].append(d)
                else:R[L]
            if not forward and u[0] not in u[1:]:R[d].append(L)
    seen=hall(R)
    if seen:
        print(len(seen),len({q for p in seen for q in R[p]}))
        for p in sorted(seen):print(p,*R[p])
    else:print('no obstruction')
if __name__=='__main__':
    U=get('tmp/small0.txt')
    rows([x for x in U if x[2][0]==-16],True)
    rows(U,False)
