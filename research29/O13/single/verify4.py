"""Rebuild the four-dimensional cases including all subdivisions."""
from verify3 import create, prepare, stage, sweep, D, TemporaryDirectory, Path, rank, fan, cones, time
from verifyhigh import phases, orbit


def check(tmp):
    T = create(tmp)
    first = phases[:[a[0] for a in phases].index("aa")+1]
    prepare(tmp,sorted({m for _,m,*_ in first if m!="sweep"}|{"pole","compact"}))
    L=[(i,R,None)for i,R in enumerate(cones())if rank(R)==4]
    print("dimension four",len(L),flush=True)
    for label,m,*args in first:
        if m=="sweep":
            L=sweep(tmp,L,*args,first=label=="i")
        else:
            L=stage(tmp,L,m,*args)
    for i,R,S in L:
        print("before subdivision",i,len(R),S,flush=True)
        assert len(R)<=5
        for g in S:
            orbit(T[g])
    L=list(fan(L))
    print("weak orders",len(L),flush=True)
    L=stage(tmp,L,"reach",4,181,1970,50,78)
    L=stage(tmp,L,"reach",5,196,6100,80,180)
    L=stage(tmp,L,"pole",6,178,17800,109,264)
    L=stage(tmp,L,"compact",9,190,58800,207,705)
    assert not L, L
    print("dimension four verified",flush=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    t=time.monotonic()
    with TemporaryDirectory(dir=D)as path:
        check(Path(path))
    print("seconds",round(time.monotonic()-t,2),flush=True)
