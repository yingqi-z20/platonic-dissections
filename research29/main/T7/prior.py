"""Repeat the independent programs listed in tetra7/INDEX.md section 5."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

SRC=Path(__file__).resolve().parents[3]/"tetra7"
PY="twogroups icosa icosa_vertices icosa_pair".split()
CPP=("anchors midpoints coarsest nextgrid oriented axis_prime icosa_one "
     "twist_one twist_pair finite_three extra_minor finite_pair first_order four_a4").split()

def main():
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'prior'
        for name in PY+CPP:
            print('checking',name,flush=True)
            if name in CPP:
                subprocess.run([os.environ.get("CXX","c++"),"-std=c++17","-O3",
                                name+".cpp","-o",exe],cwd=SRC,check=True)
                cmd=[exe]
            else:
                cmd=[sys.executable,'-B',name+".py"]
            proc=subprocess.run(cmd,cwd=SRC,text=True,capture_output=True)
            print(proc.stdout,end='',flush=True)
            if proc.stderr:
                print(proc.stderr[-1600:],end='',flush=True)
            proc.check_returncode()
            print("exit 0",name,flush=True)
    print("OK",len(PY)+len(CPP),"prior programs")
if __name__=="__main__":
    main()

