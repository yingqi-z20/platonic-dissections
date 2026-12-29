def triples(V):
    n = len(V)
    out = []
    for i, (x,a,b) in enumerate(V):
        if not i:continue
        for j, (y,c,d) in enumerate(V):
            for l, (z,m,n) in enumerate(V):
                if not (j or l):continue
                q=(a+b)*(c*m+d*n)
                if i==j:
                    q-=2*((a//2)*m + (b//2)*n) if l else 2*((a+b)//2)
                assert q>=0
                if q:
                    out.append((i,j,l,(x+y-z)%13,q))
    return out
