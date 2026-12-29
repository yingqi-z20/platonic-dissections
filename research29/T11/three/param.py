"""Group normalized cases by the number of scalar parameters, after removing scale."""
def key(l):
    a,b,c,j,v,*u=map(int,l.split());w=u[4:];u=u[:4]
    return tuple(sorted(u[i] for i in range(4) if i!=v)),u[v],tuple(sorted(w[i] for i in range(4) if i!=v))
def dimension(l):
    left,u,w=key(l)
    return max(left+(u,))+max(w)-2
if __name__=='__main__':
    import sys
    from collections import Counter
    from pathlib import Path
    L=Path(sys.argv[1]).read_text().splitlines()
    assert all(len(l.split())==13 for l in L)
    assert all(max(key(l)[2])<=2 for l in L)
    assert all(dimension(l) in (1,2,3) for l in L)
    ds=Counter(dimension(l) for l in L)
    print('remaining',len(L),'by parameter count',sorted(ds.items()))
    B=Counter((key(l)[0].count(0)+(key(l)[1]==0),key(l)[2]) for l in L)
    for (k,w),n in sorted(B.items()):print('U zeros',k,'W other ranks',w,n)
    if len(sys.argv)>2:
        for dim in ds:
            Path(sys.argv[2]+str(dim)+'.list').write_text(''.join(l+'\n' for l in L if dimension(l)==dim))
