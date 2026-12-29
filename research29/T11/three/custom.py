"""Validate a chosen list of interior test points or find such lists with Glucose."""
from orderedproof import *
from pathlib import Path
def loadproof(inp):
    acc={}
    for hdr in inp:
        p,i,m,*sites=hdr.split();i=int(i)
        assert p=='p' and i not in acc
        if m=='s':
            assert len(sites)>0 and len(sites)%3==0
            test=tuple(tuple(map(int,sites[j:j+3])) for j in range(0,len(sites),3))
        else:
            assert m in ('sparse','step') and not sites
            test=m
        rows=[]
        for row in inp:
            rows.append(row.strip())
            if row.strip()=='0':break
        else:raise RuntimeError('truncated refutation')
        acc[i]=(test,rows)
    return acc
def write(out,i,mode,rows):
    if isinstance(mode,tuple):print('p',i,'s',*(v for x in mode for v in x),file=out)
    else:print('p',i,mode,file=out)
    for s in rows:print(s,file=out)
def verify(f,certificate):
    lines=Path(f).read_text().splitlines()
    with open(certificate) as inp:cert=loadproof(inp)
    assert set(cert)==set(range(len(lines)))
    counts=Counter();total=0;largest=0
    for i,line in enumerate(lines):
        data=parse(line)
        mode,allrows=cert[i]
        if isinstance(mode,tuple):counts['subset']+=1;largest=max(largest,len(mode))
        else:counts[mode]+=1
        n=len(geometry(data[0],mode)[2])
        rup=RUP(sat(*data,mode),n)
        for row in allrows:
            s=list(map(int,row.split()))
            assert s.pop()==0 and all(0<abs(z)<=n for z in s)
            assert rup.check(s),(i,total)
            if s:rup.add(s)
            total+=1
        assert not s
    print('configurations',len(lines),dict(counts),'largest subset',largest,'RUP steps',total,'verified')
def extend(f,certfile,outfile,modes):
    from extract import case,search
    lines=Path(f).read_text().splitlines()
    with open(certfile) as inp:cert=loadproof(inp)
    start=time.time();tables={};stats=Counter()
    for i,(mode,rows) in cert.items():
        if isinstance(mode,tuple):
            tt=tables.setdefault(case(lines[i]),[])
            if mode not in tt:tt.append(mode)
    todo=sorted((i for i in range(len(lines)) if i not in cert),key=lambda i:(case(lines[i]),lines[i].split()[3]))
    print('to do',len(todo),flush=True)
    with open(outfile,'w') as out,open(outfile+'.todo','w') as fp:
        for i,(m,rows) in cert.items():write(out,i,m,rows)
        for step,i in enumerate(todo):
            core,proof,mode=search(i,lines[i],tables,modes)
            stats[mode]+=1
            if core is None:print(i,lines[i],file=fp,flush=True)
            else:write(out,i,core,proof)
            if step%100==0 or step==len(todo)-1:
                out.flush()
                print('step',step,'instance',i,case(lines[i]),stats,'t',round(time.time()-start,2),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    if sys.argv[1]=='verify':verify(*sys.argv[2:])
    elif sys.argv[1]=='extend':extend(*sys.argv[2:5],sys.argv[5:])
    else:raise ValueError('bad mode')
