from formula import *
def maplift(U):
    step=list(set(tuple((2*a+b)//4 for a,b in d) for i,j,d in moves()))
    def inc(x,y):
        # X->Y, lambda increment
        d=tuple(1 if b==a+3 else -1 if b==a-7 else 0 for a,b in zip(x,y))
        arcs[x].append((y,d))
        arcs[y].append((x,tuple(-a for a in d)))
    Y={x for x in U if min(x)>=2}
    Y.update(y for x in U for d in step if min(y:=tuple(u+t for u,t in zip(x,d)))>=2)
    for k in range(3):
        arcs=defaultdict(list)
        by=defaultdict(list)
        for y in sorted(Y):
            for d in step:
                x=tuple(a-b for a,b in zip(y,d))
                if min(x)<0:continue
                by[x].append(y)
                if k==0 and x not in U:continue
                if k==1 and x not in Y and x not in U:continue
                inc(x,y)
        seen={};conf=Counter();part=Counter()
        for u in sorted(U):
            if u not in arcs or u in seen:continue
            seen[u]=(0,)*4;q=[u]
            for x in q:
                for y,d in arcs[x]:
                    v=tuple(a+b for a,b in zip(seen[x],d))
                    if y not in seen:
                        seen[y]=v;q.append(y)
                    elif seen[y]!=v:conf[tuple(a-b for a,b in zip(v,seen[y]))]+=1
            part[len(q)]+=1
        print(k,len(U),len(Y),len(seen),len(conf),conf.most_common(4),part.most_common(6))
if __name__=='__main__':
    for file in sys.argv[1:]:maplift({tuple(map(int,s.split())) for s in open(file)})
