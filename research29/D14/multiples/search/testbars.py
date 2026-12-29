import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'search'))
import explore
from pair56 import *
def bar56():
    return sorted({normalize(v)for v,w,t in pairs()})
def bar70():
    from cube70 import signed_tables
    # basis (+++),(+--),(-+-)
    def coord(v):
        a,b,c=v
        assert (a-b)%2==(a-c)%2==0
        return ((a+b)//2,(a-c)//2,(b-c)//2)
    return sorted({normalize([coord(x)for x in s])for s in signed_tables()})
def run(bar):
    explore.P=bar()
    with explore.Solver()as solver:
        def test(d,budget=50000):
            V=set(product(*(range(n)for n in d)))
            if len(V)%7==0:
                r=solver.solve(V,budget)
                print(d,r if not r else 'yes',flush=True)
            elif len(V)%7==1:
                res=Counter()
                for v in product(*(range((n+1)//2)for n in d)):
                    r=solver.solve(V-{v},budget)
                    res[True if r else r]+=1
                print(d,'minus one',res,flush=True)
        print('lib',bar,len(explore.P),flush=True)
        for d in [(2,2,7),(2,7,2),(7,2,2),(2,2,9),(2,3,7),(2,4,7),(3,3,7),(3,4,7),(4,4,7),(2,2,14)]:test(d)
def towers(W=2,H=2,S=3):
    Z=set()
    for core in C:
        for s in (-1,1):
            V=[(x,y,z,0)for x,y,z in core]+[(0,0,0,s)]
            A=normalize(V)
            x,y,z,t=map(max,zip(*A))
            for u,v,w in product(range(W-x),range(H-y),range(S-t)):
                M=sum(1<<(a+u+W*(b+v+H*(d+w+S*c)))for a,b,c,d in A)
                assert M.bit_count()==7
                Z.add(M)
    return sorted(Z)
if __name__=='__main__':
    if len(sys.argv)>1:
        S=towers(*map(int,sys.argv[1:]))
        print(*S,sep='\n')
    else:
        run(bar56)
        run(bar70)
