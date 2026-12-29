"""Search a direct S13 decomposition in the A library, to sit between S12 and S14."""
from explore import Solver,P,path,product,json,zlib
def solve(h=13):
    V={x for x in product(range(h),repeat=3)if sum(x)<h}
    with Solver()as sl:
        for m in range(200):
            ans=sl.solve(V,10000,1)
            if ans:
                print('solved',h,len(V),len(ans),m,sl.nodes,flush=True)
                (path/f'S{h}.json').write_text(json.dumps(ans,separators=(',',':'))+'\n')
                return True
            if m%10==0:print('search',m,sl.nodes,flush=True)
    return False
if __name__=='__main__':solve()
