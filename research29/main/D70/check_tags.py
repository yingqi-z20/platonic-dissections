"""All local covers by the fixed J,K, including hypothetical mixed supports."""
from collections import Counter
from rings import G,J,K,mul,direction
from check50 import dot,one,p,q,zero,neg
g=sorted(G)
D=[direction(h) for h in g]
ALL=(1<<60)-1


def masks(S):
    return [sum(1<<g.index(mul(t,h)) for t in S) for h in g]


def covers(M):
    # Choose the first unused label and its unique covering set.
    cands=[[i for i,a in enumerate(M) if a>>j&1] for j in range(60)]
    def take(A,L):
        if not A:
            yield L
            return
        j=(A&-A).bit_length()-1
        for i in cands[j]:
            if A&M[i]==M[i]:
                yield from take(A^M[i],L+[i])
    return take(ALL,[])


def main():
    pair=Counter()
    tips=Counter()
    n=(one,zero,p)
    def val(v):
        return {-q:-1,q:1,-p*p:-4,p*p:4}[dot(n,v)]
    for z in covers(masks(J)+masks(K)):
        count=sum(i<60 for i in z)
        pair[count]+=1
        assert count in (0,6)
        if count==0:
            R=[D[i-60] for i in z]
            assert len(z)==3 and all(v in (R[0],neg(R[0])) for v in R)
            continue
        assert len(z)==6
        occ=Counter(D[i] for i in z)
        assert max(map(val,occ))>0 and max(occ.values())<=3
        # Center of a weak arm ending in the outer strip. Any outward
        # direction must be a full weak arm, since a connector takes 4 steps.
        if all(val(v)<0 or (val(v)==1 and m==3) for v,m in occ.items()):
            t=tuple(sorted((val(v),m) for v,m in occ.items()))
            assert t.count((1,3))==1 and sum(a==-1 for a,m in t)==1
            tips[t]+=1
    assert pair=={6:8000,0:80} and sum(tips.values())==20
    print('center and arm covers',pair[6],pair[0], 'mixed 0')
    for key in sorted(tips):
        print(key,tips[key])


if __name__=="__main__":
    main()
