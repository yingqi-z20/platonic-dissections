"""Generate RUP traces using PySAT. Only checkneg.py is needed for verification."""
from pathlib import Path
from pysat.solvers import Solver
from negative import read_points
for fn in sorted(Path(__file__).with_name('cert').glob('neg*.dat')):
    t,P=read_points(fn)
    n,cls,nb=t.formula(P)
    with Solver(name='g4',bootstrap_with=cls,with_proof=True) as q:
        assert q.solve() is False
        records=[r.strip() for r in q.get_proof() if not r.startswith('d')]
        if not records or records[-1]!='0':records.append('0')
        print(fn.name,len(P),n,nb,len(cls),len(records))
        fn.with_suffix('.rup').write_text('\n'.join(records)+'\n')
