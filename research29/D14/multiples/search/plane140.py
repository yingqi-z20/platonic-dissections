import testbars
from testbars import explore
from itertools import combinations
def forms():
    return sorted({tuple(sorted([(0,0,0)]+[(i*x,i*y,0)for i in (1,2,3)for x,y in (u,v)]))
        for u,v in combinations([(1,0),(0,1),(-1,0),(0,-1)],2)})
def run():
    explore.P=forms()
    with explore.Solver()as T:
        for J in range(3,14):
            for h in range(1,4):
                for cut in range(0,min(7,J)):
                    V={(x,y,0)for y in range(J)for x in range(h+3*y)}
                    if 3*J-3+h>26:continue
                    for i in range(0,min(h+3*cut,7)):
                        W={(x,y,z)for x,y,z in V if y>=cut or x>=i}
                        if len(W)%7:continue
                        sol=T.solve(W,1000000)
                        if sol:print('FOUND',J,h,cut,i,sol,flush=True);return
                    if cut==0:
                        for end in range(4,min(h+3*J-3,26)):
                            W={(x,y,z)for x,y,z in V if y<J-1 or x<end}
                            if len(W)%7:continue
                            sol=T.solve(W,2000000)
                            if sol:print('SAM',J,h,end,sol,flush=True);return
if __name__=='__main__':run()
