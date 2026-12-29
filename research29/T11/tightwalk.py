from weight import *
def lift(w,s,z):
    seen={}
    hist=Counter()
    for root in w:
        if root in seen:continue
        seen[root]=(0,)*4
        q=[root];delta=set();spread=0
        for x in q:
            X=w[x];c=seen[x]
            for g in G:
                for sign,p in [(1,slotA(g)),(-1,slotB(g))]:
                    if sign<0 and min(x)<s:continue
                    y=image(x,g,s,z,sign)
                    h=slotB(g) if sign>0 else slotA(g)
                    if min(y)<(s if sign>0 else 0) or y not in w or min(X[p],w[y][h])>=0: continue
                    d=tuple(a+sign*((i==3)-(i==0)) for a,i in zip(c,g))
                    spread=max(spread,max(map(abs,d)))
                    if y not in seen:seen[y]=d;q.append(y)
                    elif seen[y]!=d:delta.add(tuple(a-b for a,b in zip(d,seen[y])))
        hist[len(q),spread,len(delta)]+=1
    print(hist.most_common(25))
    return seen
if __name__=='__main__':lift(get(sys.argv[1],int(sys.argv[2])),2,3)
