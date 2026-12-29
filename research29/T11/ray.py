from pump import *
def rays(S,start,directions):
    todo=set(directions);hist={}
    item=(V,start)
    queue=[item];prev={item:None}
    for z,w in queue:
        if z in todo and w==start:
            path=[];y=z,w
            while y is not None:path.append(y);y=prev[y]
            hist[z]=path[::-1];todo.remove(z)
            if not todo:break
        for a,d in E[w].items():
            if a not in S:continue
            u=add(z,d),a
            if u not in prev:
                prev[u]=(z,w);queue.append(u)
        if len(prev)>500000:break
    return hist
if __name__=='__main__':
    dirs=set(itertools.permutations((-11,0,0,11)))|set(itertools.permutations((-33,11,11,11)))
    for S in parts[:2]:
        r=rays(S,S[0],dirs)
        print(S[0],sorted((len(p)-1,z) for z,p in r.items()))
