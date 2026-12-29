from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'cycles'))
from model import *
def allmatch(s,z,w,C):
    v=(-2*s-z,s,s,z)
    dc=[sum(w[i]*v[g[i]] for i in range(4))%11 for g in G]
    D=[tuple(v[i] for i in g) for g in G]
    src={(j,a):[(g,8*((j+dc[g])%11)+B[g]) for g in range(24) if A[g]==a and (j+dc[g])%11 in C] for j in range(11) if j not in C for a in range(3)}
    order=sorted(src,key=lambda x:len(src[x]))
    ans={}
    def dfs(depth,history,total):
        if depth==len(order):
            yield total,ans.copy()
            return
        k=order[depth]
        for g,t in src[k]:
            if history>>t&1:continue
            ans[k]=g
            yield from dfs(depth+1,history|1<<t,add(total,D[g]))
    yield from dfs(0,0,(0,0,0,0))
def study(s,z,w,C):
    diff=Counter();good=Counter()
    total=0
    for v,F in allmatch(s,z,w,C):
        total+=1
        diff[v]+=1
        if all(x%11==0 for x in v):good[v]+=1
    print(s,z,w,C,total,len(diff),len(good),good.most_common(8))
if __name__=='__main__':
    study(3,4,(0,1,2,3),{0,2,4})
    study(12,13,(0,1,0,10),{0,2,4})
    study(12,23,(0,1,3,4),{0,1,2})
