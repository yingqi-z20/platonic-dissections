from symbolic import *
from traceback import print_exc
if __name__=='__main__':
    cases=[(b,j)for b,L in enumerate(rays())for j in range(len(L))]
    for b,j in cases[1:]:
        print('case',b,j,flush=True)
        try:print('resolved',b,j,run(b,j,60000,48),flush=True)
        except Exception:print_exc()
