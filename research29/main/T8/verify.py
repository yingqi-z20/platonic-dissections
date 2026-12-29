"""Recheck the eight proper placements and the exported 3D coordinates."""
from pathlib import Path
from itertools import combinations,permutations
import subprocess
import sys
import json

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
P=tuple(permutations(range(4)))


def require(test,message):
    if not test:
        raise ValueError(message)


def main():
    cert=HERE/'connected.json'
    placement=json.loads(cert.read_text())
    require((placement['poly'],placement['N'],placement['k'])==('T',8,8),'parent')
    K=[0,7,16,23]
    L=[4,8,15,19]
    expected=[]
    for i in K+L:
        p=P[i]
        t=[int(j==p[2 if i in K else 3])-int(j==p[2]) for j in range(4)]
        expected.append([1,list(p),t])
        require(sum(a>b for a,b in combinations(p,2))%2==0,'orientation')
    require(placement['maps']==expected,'wrong table')
    require(placement['bands']==[[0,list(P[i]),1] for i in [0,1,6]],'bands')
    for check,args in [('check.py',['--full']),('export.py',['--audit'])]:
        subprocess.run([sys.executable,'-B',BASE/'connected'/check,*args,cert],check=True)
    data=subprocess.check_output([sys.executable,'-B',BASE/'connected'/'export.py',cert])
    actual=json.loads((HERE/'coordinates.json').read_bytes())
    require(json.loads(data)==actual,'3D coordinates differ')
    require(len(actual['cells'])==6192 and actual['denominator']==14400,'3D size')
    print('PASS motions and all 3D coordinates')


if __name__=='__main__':
    main()
