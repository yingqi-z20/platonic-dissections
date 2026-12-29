"""Exact cover trial on one integer layer of the two-pretranslation model."""
from pathlib import Path
import sys, time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from satlayer import rules
from pysat.solvers import Solver

def solve(n,name,budget,proof=False):
    t=time.monotonic()
    with Solver(name=name,bootstrap_with=rules(n),with_proof=proof) as s:
        print(n,name,s.nof_vars(),s.nof_clauses(),flush=True)
        s.conf_budget(budget)
        r=s.solve_limited()
        print(n,name,r,s.accum_stats(),time.monotonic()-t,flush=True)
        if r is True:Path('tmp/layers/%d_%s.model'%(n,name)).write_text(' '.join(map(str,s.get_model())))
        if r is False and proof:
            with open('tmp/layers/%d_%s.rup'%(n,name),'w') as f:
                for row in s.get_proof():print(row,file=f)
if __name__=='__main__':solve(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),len(sys.argv)>4)
