"""Locate a compact geometric explanation of the four-point obstruction."""
from side import *
def short(s,d,P,flag,verbose=0):
    mv=list(moves(s,s+d));G=list(permutations(range(4)))
    Y={x for x in P if min(x)>=s}
    Y.update(y for x in P for h,(a,b,c) in enumerate(mv) if min(y:=plus(x,a,1))>=s)
    target=defaultdict(list);A=defaultdict(list);D={};rn={}
    def var(x):
        if x not in D:D[x]=1+len(D);rn[D[x]]=x
        return D[x]
    cls=[];keys=defaultdict(list)
    def group(k,c):
        keys[k].append(c)
    for y in sorted(Y):
        for j in range(8):target[y,j]=[-var(y)]
        for g,(dist,a,b) in zip(G,mv):
            x=plus(y,dist,-1)
            if min(x)<0:continue
            i,k,p,l=r=tuple(g.index(t) for t in (0,2,3,1))
            t=var((''.join(map(str,r)),x,y,a,b))
            A[x,a].append(t);target[y,b].append(t)
            if x in Y:group(('B',x),[-t,-var(x)])
            v=(17*s+2*d-sum(x)-.1,x[0]+.01,x[1]+.02,x[2]+.03)
            if k!=0 and i!=0 and v[i]<v[k] or k==0 and v[i]<v[k]:
                if p!=0 and (v[l]>v[p])==(flag==6):group(('neg',t),[-t])
                if l!=0 and p==0 and v[p]>v[l] and flag==4:group(('neg',t),[-t])
    for k,row in target.items():
        group(('T',k),row)
        for a,b in combinations(row,2):group(('T',k),[-a,-b])
    for k,row in A.items():
        for a,b in combinations(row,2):group(('A',k),[-a,-b])
        if k[0] in P:group(('X',k),row+([var(k[0])] if k[0] in Y else []))
    for k,rows in list(keys.items()):
        e=var(k)
        for c in rows:cls.append(c+[-e])
    with Solver(name='cd19',bootstrap_with=cls) as sl:
        core=[var(k) for k in keys]
        if sl.solve(assumptions=core):return
        core=sl.get_core()
        for i in core[:]:
            if i in core and sl.solve(assumptions=[j for j in core if i!=j]) is False:core=sl.get_core()
        u=set();v=set()
        for i in core:
            name=rn[i]
            if name[0]!='neg':
                if name[0]=='T':u.add(name[1])
                if name[0] in 'AX':v.add(name[1])
                print(name)
            else:print(name[0],rn[name[1]])
        if not verbose:return
        allv={z for i in core for c in keys[rn[i]] for z in map(abs,c)}
        print('labels')
        for t in sorted(allv):
            a=rn[t]
            if len(a)<5:continue
            if (a[2],a[4]) in u or (a[1],a[3]) in v:
                print(t,a[0],a[1],a[3],'*' if (a[1],a[3]) in v else '-',a[2],a[4],'*' if (a[2],a[4]) in u else '-')
if __name__=='__main__':
    s,d=2,1
    P=[(0,4*s-d+i*d,4*s-d+j*d) for i in range(2)for j in range(2)]
    short(s,d,P,6,1)
