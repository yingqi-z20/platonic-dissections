from test import *
def grid(r,a,d,corner=0):
    e=1 if any(sum(r[k:k+3])%2 for k in (0,3,6))else 2
    assert d*2<13*e
    def inside(u):
        return max(wall(u))<=0 and sum(u)<=-corner
    def ok(u,i,h):
        if not inside(u):return False
        if u!=zero or a==0:return True
        return i==0 and ev(h,1)==1 or i==2 and a!=4 and ev(h,1)==a
    pts=[(-x,y,z)for x in range(d+1)for y in range(-x,x+1)for z in range(-x,x+1)if inside((-x,y,z)) and (x+y+z)%e==0]
    D=[[act(I[h],r[i:i+3])for h in range(48)]for i in (0,3,6)]
    n=0;rows=[];labels={};force=[]
    for q in pts:
        row=[]
        for i in range(3):
            V=[]
            for h in range(48):
                p=lin(q,D[i][h],-1)
                if (p,h)not in labels:
                    take=all(ok(lin(p,D[j][h]),j,h)for j in range(3))
                    n+=take;labels[p,h]=n if take else 0
                v=labels[p,h]
                if q==zero and a and i==(0 if a==4 else 2)and v:force.append([v])
                V.append(v)
            row.append(V)
        rows.append(row)
    assert not a or corner or len(force)==8
    return rows,(n,force)
if __name__=='__main__':
 for name,a,W,R in parse(sys.stdin):
    if len(R)>1:continue
    for d,c in [(3,0),(4,0),(5,0),(6,0),(6,1)]:
        if not W:break
        V,f=grid(R[0],a,d,c)
        Z=[test(V,w,'cadical195',5000,f)for w in W]
        print(name,d,c,len(W),Z.count(True),Z.count(None),file=sys.stderr)
        W=[w for w,b in zip(W,Z)if b is not False]
    if W:printone(name,a,W,R)
