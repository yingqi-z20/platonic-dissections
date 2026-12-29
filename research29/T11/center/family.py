from negrun import *
def narrow(t,k,m,r,h,c=6):
    Q=[[] for _ in range(4)]
    for b in range(-k,k+1):
        for a in range(-k,c+k+1):
            x=t.coord(a,b)
            if min(x)>=0 and all(v<=c*s for v,s in zip(x,t.s)):
                Q[a%4].append(x)
    return sorted({(x,y,z) for j in range(4)
        for x in Q[j] for y in Q[(j+r)%4] for z in Q[(j+h)%4]
        if all(a+b+e<=m*s for a,b,e,s in zip(x,y,z,t.s))
        and any(t.lt(u,t.s) for u in (x,y,z))})
def scan(t,rr):
    for k,m,c in [(3,8,6),(4,10,8),(6,10,8)]:
        for a,b in rr:
            P=narrow(t,k,m,a,b,c)
            if len(P)>19000:continue
            print('class',a,b,k,m,c,end=' ')
            W=shrink(t,P,budget=1800)
            if W:
                print('found',len(W),flush=True)
                save(t,W)
                return W
if __name__=='__main__':
    for flag in sys.argv[1:]:
        t=Test(*flag.split(','))
        scan(t,[(3,3),(0,0),(1,1),(2,2),(0,3),(1,2)])
