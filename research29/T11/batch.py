import sys
from pathlib import Path
from steps import steps
def batch(tag):
    name=f'bt{tag}'
    src=f'tmp/dense/d{tag}.best'
    for r,w in [(31,5),(31,4),(26,4),(25,3)]:
        nxt=steps(tag,src,name,[(r,w)],4,12000)
        if nxt==src:continue
        if w<5:nxt=steps(tag,nxt,name+'b',[(31,5)],6,18000)
        if '_5_31.ok' in nxt:
            nxt=steps(tag,nxt,name+'c',[(35,5),(39,5),(43,5)],4,16000)
        print('best',tag,nxt,flush=True);return
    print('miss',tag,flush=True)
if __name__=='__main__':
    for t in sys.argv[1:]:batch(int(t))
