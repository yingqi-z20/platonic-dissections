"""Edge descent for real translations, with input groups of the cosets."""
from collections import Counter
from pathlib import Path
from inspectrows import labels, mul, inv, Id, shape, typ

def group(g):
    ans={mul(inv(g[0]),h) for h in g}
    assert len(ans)==len(g) and Id in ans
    assert all(mul(x,y) in ans for x in ans for y in ans)
    assert {mul(inv(x),y) for x in g for y in g}==ans
    return ans

def criterion(line):
    a,q,A,B,C,u,w,_,_=labels(line)
    G=group(A)
    assert all(len({h[i] for h in G})==4 for i in range(4))
    K=group(C)
    assert all(h[q]==q for h in K)
    assert len(K)==3 and w[a]==w[q]==min(w)==1
    if u.count(0)>1:return 'twozeros'
    assert u.count(0)==1 and q!=a
    s,=[g for g in G if g[q]==a]
    if s[a]!=q:return 'cycle'
    b,c=[i for i in range(4) if i not in (a,q)]
    for i,j in ((b,c),(c,b)):
        r,=[h for h in K if h[i]==a]
        assert r[a]==j and r[j]==i
        t,=[g for g in G if g[j]==a]
        assert t[a] in (b,c) and {t[q],t[i]}=={0,1,2,3}-{a,t[a]}
    if w[b]==w[c]:return 'edge'
    assert shape(w)=='1112'
    return 'unequal'

if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    src=Path('tmp/three/u.list').read_text().splitlines()
    count=Counter();dims=Counter();out=[];others=Counter()
    for l in src:
        a,q,A,B,C,u,w,_,_=labels(l)
        y=criterion(l)
        count[y,shape(w)]+=1
        if y=='edge':continue
        if y=='unequal':others[typ(A),typ(B)]+=1
        out.append(l)
        dims[max(u)+max(w)-2]+=1
    print('input',len(src),'classes',sorted(count.items()))
    print('unequal orientations',sorted(others.items()))
    print('retained',len(out),'dimensions',sorted(dims.items()))
    Path('tmp/three/edge.list').write_text(''.join(l+'\n' for l in out))
