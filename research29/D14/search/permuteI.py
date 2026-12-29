"""Use orientation-reversing arrows as well as preserving arrows in I28."""
import explore as ex
from itertools import product,permutations
def include(mirror):
    table={}
    for j,U in enumerate(ORIG):
        for s in permutations(range(3)):
            if not mirror and s not in ((0,1,2),(1,2,0),(2,0,1)):continue
            V=tuple(sorted(tuple(u[i]for i in s)for u in U))
            table.setdefault(V,(j,*s))
    ex.P=list(table)
    return list(table.values())
ORIG=ex.P
def save(steps,table,h):
    (ex.path/f'S{h}permute.json').write_text(ex.json.dumps([[*table[j],*t]for j,*t in steps],separators=(',',':'))+'\n')
if __name__=='__main__':
 for rev in [False,True]:
    table=include(rev)
    print('lib',len(table),flush=True)
    with ex.Solver()as sl:
        for h in [5,6,7,13]:
            V={v for v in product(range(h),repeat=3)if sum(v)<h}
            z=sl.solve(V,30000)
            print(h,sl.nodes,z if not z else len(z),flush=True)
            if z:save(z,table,h)
