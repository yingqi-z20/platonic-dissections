"""Necessary orientation constraints in uniform.md. Run after three/last.sh."""
from inspectrows import leftover, labels, shape, mul, inv
from collections import Counter
from pathlib import Path
import sys

def passes(line):
    a,q,A,B,C,u,w,ms,D=labels(line)
    if max(w)>1:return 'other'
    assert u.count(max(u))==1
    l=u.index(max(u))
    if a==q:return 'six'
    if l not in (a,q):return 'descent'
    M={mul(inv(y),x) for x in A for y in B if y[l]==x[a]}
    if l==q:
        if u.count(0)==1:return 'cube'
        for p in M:
            if u[p[l]]:return 'zero'
            if all(u[i]+u[p[i]]>0 for i in range(4) if i not in (a,l)):return 'cube'
        return 'q'
    I=[i for i in range(4) if i!=a]
    assert M==ms
    if len({tuple(u[g[i]] for i in I) for g in M})>1:return 'orientation'
    if min(u[i] for i in I)==0 and sorted(u)==[0,1,1,2]:
        for g in M:
            if sum(i==g[i] for i in I)==1 and any(u[i]>0 and g[i]==i for i in I):
                return 'threshold'
    if sorted(u)==[0,1,2,3]:
        for g in M:
            fix=[i for i in I if g[i]==i]
            if len(fix)==3 or (len(fix)==1 and u[fix[0]]==2):
                return 'threshold'
    return 'a'
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    kinds=Counter()
    table=Counter()
    dims=Counter()
    rows=[]
    for line in leftover():
        a,q,A,B,C,u,w,ms,D=labels(line)
        result=passes(line)
        kinds[result]+=1
        if result in ('other','a','q'):
            rows.append(line)
            if result!='other':table[shape(u),result]+=1
            dims[max(u)+max(w)-2]+=1
    print('input',sum(kinds.values()),'classes',sorted(kinds.items()))
    print('retained W uniform',sorted(table.items()))
    print('remaining',len(rows),'dimensions',sorted(dims.items()))
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(''.join(s+'\n' for s in rows))
