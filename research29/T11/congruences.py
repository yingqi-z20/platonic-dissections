"""Pure Python check of all four congruences after changing the indicated cycles."""
from reroute import *
from copy import copy
K=108
def update(e,seq):
    alt=copy(e)
    alt.rows=e.rows.copy()
    for u,g in seq:
        p,s=divmod(u,3);r=alt.rows[p]
        alt.rows[p]=r[:s]+chr(g+65)+r[s+1:]
    return alt
def charges(e):
    i,j=e.i,e.j
    assert K>=max(e.a,e.b)+7
    # A dart can enter or leave the corner by several faces of its far cut.
    # Assign it to the least numbered coordinate which crosses the cut.
    res=[[0]*11 for _ in range(4)]
    for x in range(K+7):
        for y in range(K+7):
            for c in range(11):
                if x<e.a-3 and y<e.b-3:
                    r=e.row(x,y,c)
                    if r=='.':continue
                    opts=[ord(s)-65 for s in r if s!='-']
                else:
                    opts=[g for g in range(24) if e.selected(x,y,c,g)]
                for g in opts:
                    d=D[g][0];u=x+d[i];v=y+d[j]
                    for k in range(4):
                        if k in (i,j): continue
                        t=6-i-j-k
                        if d[t]>0:
                            if x>=K or y>=K or i<t and u>=K or j<t and v>=K:continue
                            start=K-d[t];stop=K;inc=1
                        else:
                            if u>=K or v>=K or i<t and x>=K or j<t and y>=K:continue
                            start=K;stop=K-d[t];inc=-1
                        val=c-(i-k)*x-(j-k)*y
                        for h in range(start,stop):
                            res[k][(val-(t-k)*h)%11]+=inc
    return res
def add(a,b,sgn=1):return [[x+y*sgn for x,y in zip(l,r)] for l,r in zip(a,b)]
def check():
    if not __debug__:raise RuntimeError('run without -O')
    base=[[0]*11 for _ in range(4)]
    choices={}
    for e in edges():
        orig=charges(e)
        base=add(base,orig)
        fn=ROOT/'edges'/(e.name+'.cycles')
        if not fn.exists():continue
        for line in fn.read_text().splitlines():
            f,*r=map(int,line.split())
            assert len(r)%2==0
            seq=list(zip(r[::2],r[1::2]))
            apply(e,seq)
            alt=update(e,seq);chg=add(charges(alt),orig,-1)
            print(e.name,'change',f, [list(set(v)) for v in chg],flush=True)
            choices[e.name,f]=chg
    for m,q,edge,f in [(1,1,'03',-2),(2,1,'03',1),(3,7,'23',-4)]:
        new=add(base,choices[edge,f])
        for off in range(11):
            assert any((3*K**3-base[k][(off-k*m)%11])%11 for k in range(4))
        def numbers(A):return [3*K**3-A[k][(q-k*m)%11] for k in range(4)]
        x=numbers(new)
        assert all(t%11==0 for t in x)
        print('N = -%d (mod 11), offset %d, edge %s, cycle %d'%(m,q,edge,f),
            'old residues',[t%11 for t in numbers(base)],'new B totals',[t//11 for t in x],flush=True)
if __name__=='__main__':check()
