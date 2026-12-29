from shrink import *
for k,n,r in [(2,40,0),(3,40,0),(2,39,-1),(3,39,-1),(3,39,3)]:
    E=[(2,1,38,n)]
    t=time.time()
    print('new',k,n,r,flush=True)
    U=sorted({p for x in reps(E,k,r) for p in permutations(x)})
    top,cls,m,b=formula(E,U,True)
    with Solver(name='cd19',bootstrap_with=cls) as s:
        s.conf_budget(11000)
        ans=s.solve_limited()
        print('trial',top,m,ans,s.accum_stats()['conflicts'],round(time.time()-t,2),flush=True)
    del cls
    if ans is False:calc(E,k,r,f'tmp/n{n}_{k}_{r}')
