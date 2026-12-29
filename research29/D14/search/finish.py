from build import *
def rescue(group='cap',tries=200,budget=20000):
    rec=load(group)
    t0=time.monotonic()
    rng=random.Random(32)
    with Solver()as sl:
        for i,S,inputs,outputs in geo.cases(group):
            for inc in inputs:
                key=f'{i} {inc}'
                if key in rec:continue
                print('try',key,flush=True)
                for itr in range(tries):
                    j=rng.randrange(3)
                    out=rng.choice([s for s in geo.ports[len(S)%7]if s in outputs])
                    V=geo.expand(geo.cyclic(S,j),inc,out)
                    if (z:=sl.solve(V,budget,1)):
                        rec[key]=[j,out,z]
                        check_record(S,inc,outputs,rec[key])
                        release(group,rec)
                        print('ok',key,j,out,itr,sl.nodes,round(time.monotonic()-t0,2),flush=True)
                        break
                else:print('miss',key,sl.nodes,round(time.monotonic()-t0,2),flush=True)
if __name__=='__main__':rescue()
