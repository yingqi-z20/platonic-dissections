"""Run all proof and supplemental checks in this directory in sequence, with no bytecode writes."""
from pathlib import Path
import sys,subprocess

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    jobs=[('check_d14.py',), ('check_phases.py',), ('check28.py',),
          ('../../golden/fourteen/check.py',), ('ico/verify.py',),
          ('check140.py',), ('multiples/check_local.py',), ('replay_boards.py','32')]
    for source,*args in jobs:
        print('\n>>>',source,*args,flush=True)
        subprocess.run([sys.executable,'-B',str(here/source),*args],cwd=here,check=True)
    print('\nAll finite checks passed. The general assembly arguments are in the manuscripts.')
