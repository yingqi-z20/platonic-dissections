from itertools import combinations,product,permutations
from collections import Counter
from boards import D
def candidates(repeat=False):
    seen=set()
    for h in product(range(11),repeat=2):
        p=(0,1,*h)
        if not repeat and len(set(p))<4:continue
        for u,v in combinations(range(1,11),2):
            b={0,u,v}
            label=min((tuple(sorted(((x-y)*k)%11 for x in p)),tuple(sorted(((x-z)*k)%11 for x in b))) for y in p for z in b for k in range(1,11))
            if label in seen:continue
            seen.add(label)
            yield p,b

def graph(p,b):
    g=[[] for _ in range(11*11)]
    for c in range(11):
        for j,(d,_,a,r) in enumerate(D):
            y=(c+sum(q*t for q,t in zip(p,d)))%11
            L=c*11+a;R=y*11+3+r
            if y in b:g[L].append((R,j))
            if c not in b:g[R].append((L,j))
    return g

def test(p,b):
    g=graph(p,b)
    slots=[11*c+k for c in range(11) for k in (range(3,11) if c in b else range(3))]
    if any(not g[s] for s in slots):return
    match={}
    def dfs(x,visited):
        if x in visited:return False
        visited.add(x)
        for y,j in g[x]:
            if y not in match or dfs(match[y][0],visited):
                match[y]=x,j;return True
        return False
    if any(not dfs(x,set()) for x in slots if x%11<3):return
    drop=[]
    for c in b:
        drop.append(sum(not g[11*c+i] for i in range(3))+sum(len(g[x])==1 for i in range(3,11) for x,j in g[11*c+i]))
    print(p,sorted(b),'degrees',Counter(len(g[x]) for x in slots),'drop',drop,'flux',[sum(D[j][0][i] for x,j in match.values()) for i in range(4)])
    return True
if __name__=='__main__':
    print('total',sum(test(*r) is True for r in candidates(True)))
