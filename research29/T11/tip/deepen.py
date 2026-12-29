"""Find a reverse alternating loop with strictly positive transverse drift."""
from lines import *
from collections import deque
def deeper(S,q,base,axes):
    nodes=[(q,V,())];seen={(q,V)}
    prev={a:[] for a in S}
    for a in S:
        for b,u in E[a].items():
            if b in S and a!=b:prev[b].append((a,sub(V,u)))
    for k,z,seq in nodes:
        if k==q and min(z[i] for i in axes)>0:return seq,z
        if len(seq)>=24:continue
        for t,dz in prev[k]:
            y=add(z,dz);l=ab[t[1],inv[t][1]];b=add(y,d(l))
            if min(min(y[i],b[i])+base[i] for i in axes)<0:continue
            if (t,y) not in seen:
                seen.add((t,y));nodes.append((t,y,seq+(l,)))
    return None
def loops(tag):
    v=tag%10;h=3-v;axes=[i for i in range(4) if i not in (v,h)]
    for c,g,F in templates(v,h):
        low=[min(min(u[i],b[i]) for u,k,e,b,t in F) for i in range(4)]
        opts=[]
        for j,(u,k,e,b,t) in enumerate(F):
            step=deeper(parts[c],k,sub(u,low),axes)
            if step:opts.append((len(step[0]),j,step))
        print(c,g,min(opts),flush=True)
if __name__=='__main__':loops(int(sys.argv[1]))
