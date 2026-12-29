"""Warm starts for extending a solved corner inside the cube."""
import subprocess as sp,sys,os,re
from pathlib import Path
from shelfsat import run
def adjust(tag,src,pre,r,w,secs,seed):
    def execute(prog,options,log):
        with open('tmp/collar.dat','rb') as inp,open(log,'w') as out:
            sp.run(['tmp/'+prog,str(tag),*map(str,options)],stdin=inp,stderr=out,check=True)
    tmp=src
    if secs>0:
        execute('shelf',[src,pre,secs,r,w,35,22,0,seed],pre+'.log')
        tmp=pre+'.last'
    def check(t,suffix):
        log=pre+suffix
        execute('ports',[t,w,r,pre+'.ok'],log)
        data=Path(log).read_text()
        hits=list(map(int,re.findall(r'pending (\d+)',data)))
        depth=list(map(int,re.findall(r'(\d+):\d+',re.sub('min:.*','',data))))
        print('test',tag,w,r,'free',hits,'max zone',max(depth,default=0),flush=True)
        assert len(hits)==2
        return sum(hits)==0,max(depth,default=0)*10+9
    return check(tmp,'.chk'),check
def steps(tag,src,base,seq,secs=3,budget=12000,seed=123):
    for r,w in seq:
        pre=f'tmp/{base}_{w}_{r}'
        (ok,maxr),check=adjust(tag,src,pre,r,w,secs,seed)
        if not ok:
            if maxr>r+20:
                print('remote hole',maxr);return src
            sat=pre+'.sol'
            assert not Path(sat).exists()
            run(pre+'.ok',sat,tag%10,max(maxr+3,r+10),r,w,budget,'cd19')
            if not Path(sat).exists():return src
            assert check(sat,'.sch')[0]
        src=pre+'.ok';print('solved',src,flush=True)
    return src
if __name__=='__main__':
    tag,src,base,secs,budget,*seq=sys.argv[1:]
    steps(int(tag),src,base,[tuple(int(z) for z in x.split(',')) for x in seq],int(secs),int(budget),int(os.getenv('RNG','123')))
