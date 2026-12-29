"""Build the input for a fully covered boundary and four bounded remaining corners."""
import sys,gzip,io,contextlib
from edgecheck import D,ROOT,walls
from tubes import tables,plan
def generate():
    with contextlib.redirect_stdout(io.StringIO()):walls()
    for d,t,a,b in D:print(*d,a,b)
    for layer in range(1,4):
        print(layer,plan[layer][0])
        for v in range(4):
            f,=(ROOT/'arms').glob(str(10*layer+v)+'-*.txt.gz')
            with gzip.open(f,'rt') as src:
                m=int(src.readline())
                assert f.name==f'{layer}{v}-{m}-{m}-5.txt.gz'
                print(v,m);sys.stdout.write(src.read());print(-1)
        for (i,j),edge in sorted(tables(layer).items()):
            print(i,j)
            for a in range(107):
                r=[]
                for b in range(107):
                    for c in range(11):
                        if a<edge.a-3 and b<edge.b-3:
                            row=edge.row(a,b,c)
                            if row=='.':r.append('...');continue
                            if '-' not in row:r.append(row);continue
                        row=['.']*3
                        for g,(_,_,p,_) in enumerate(D):
                            if edge.selected(a,b,c,g):
                                assert row[p]=='.'
                                row[p]=chr(65+g)
                        assert row.count('.') in (0,3)
                        r.extend(row)
                print(''.join(r))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    generate()
