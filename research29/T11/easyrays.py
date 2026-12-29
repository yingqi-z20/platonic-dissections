from ray import *
for j,S in enumerate(parts[:2]):
 for v in range(4):
    for h in range(4):
        if v==h:continue
        lo=tuple(11*((i==h)-(i==v)) for i in range(4));hi=sub(V,lo)
        P=rays(S,S[0],(lo,hi))
        def size(z):
            if z not in P:return -1
            k=[i for i in range(4) if i!=h and i!=v]
            ok=len(set((x[h]%11,x[k[0]],x[k[1]],a) for x,a in P[z]))==len(P[z])-1
            return (len(P[z])-1)*(1 if ok else -1)
        print(j,v,h,size(lo),size(hi),flush=True)
