"""Find positive D14 certificates. Verification is separate. No proof uses search exhaustiveness."""
from pathlib import Path
import itertools,sys,json,zlib,random,time
import geometry14 as geo
from explore import Solver, P, path
from transfer import solve,singleton
from offset import parse,fmt
from split import family,testcap
from short import query

def release(g,records):
    (path/(g+'.z')).write_bytes(zlib.compress(json.dumps(records,separators=(',',':')).encode(),9))

def load(g):
    f=path/(g+'.z')
    if not f.exists():return {}
    return json.loads(zlib.decompress(f.read_bytes()))

def stamp(S,f,g,table,sl,budget,mode):
    key=(S,f,g)
    if key not in table or table[key]is None:
        table[key]=solve(sl,S,f,g,budget,mode)
    return table[key]

def slab_solve(sl,S,f,H,budget,cache):
    if len(S)>=104:
        W=frozenset(v for v in S if min(v[:2])>=2)
        p=geo.patch(len(W)%7)
        if p<=W:
            if (a:=stamp(W-p,singleton(),singleton(),cache,sl,budget,0)):
                if (b:=query(sl,(S-W)|p,f,H,budget)):
                    g,c=b
                    return g,c+a
    for m in (0,1,1):
        if (a:=query(sl,S,f,H,budget,m)):return a
    return None

def find(group,S,inc,outputs,sl,budget,cache):
    f=parse(inc)
    H=[[parse(h)for h in row if h in outputs]for row in geo.ports]
    if group=='cap':
        a=testcap(sl,S,H,budget,k=6)
        if a:
            j,g,v=a
            return [j,fmt(g),v]
    elif group=='center':
        if (v:=sl.solve(S,budget)):return [0,'+',v]
    elif group=='slab':
        if (a:=slab_solve(sl,S,f,H,budget,cache)):
            g,v=a
            return [0,fmt(g),v]
    else:
        if (a:=query(sl,S,f,H,budget)):
            g,v=a
            return [0,fmt(g),v]

def check_record(S,inc,outputs,r):
    j,h,v=r
    assert h in outputs
    Q=geo.expand(geo.cyclic(S,j),inc,h)
    got=set()
    for idx,x,y,z in v:
        U={(x+a,y+b,z+c)for a,b,c in P[idx]}
        assert not got&U and U<=Q
        got|=U
    assert Q==got

def build(group,budget=3500):
 t0=time.monotonic()
 C=list(geo.cases(group))
 rec=load(group)
 cache={}
 missed=[]
 print(group,len(C),'shapes',len(rec),'reused',flush=True)
 with Solver()as sl:
    for i,S,inputs,outputs in C:
       for inc in inputs:
          key=f'{i} {inc}'
          if key in rec:continue
          r=find(group,S,inc,outputs,sl,budget,cache)
          if r:
             check_record(S,inc,outputs,r)
             rec[key]=r
          else:
             missed.append((i,len(S),inc))
       if i%100==0:
          print(i,len(rec),len(missed),sl.nodes,round(time.monotonic()-t0,2),flush=True)
          release(group,rec)
    release(group,rec)
    print(group,len(rec),'missed',len(missed),missed[:40],sl.nodes,round(time.monotonic()-t0,2),flush=True)
 return missed
if __name__=='__main__':
 for g in sys.argv[2:]:build(g,int(sys.argv[1]))
