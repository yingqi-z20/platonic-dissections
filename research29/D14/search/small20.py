"""Six residual pillars for the S20/S19/S21 construction."""
from explore import *
def patch20():
    return {(x,y,z)for j in range(3)for k in range(3-j)
            for x in range(12-2*(j+k))for y in range(2*j,2*j+2)for z in range(2*k,2*k+2)}
if __name__=='__main__':
    with Solver()as sl:
        for i in range(40):
            sol=sl.solve(patch20(),30000,int(i>0))
            if sol:
                print('solved',len(sol),sl.nodes)
                (path/'patch20.json').write_text(json.dumps(sol,separators=(',',':'))+'\n')
                break
