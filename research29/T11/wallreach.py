from pipecheck import *
from edgecheck import D as moves,walls,w
def wall(i,A):
    def tag(t,c,g):
        return w.selected(A,i,t,c,g)
    H=160
    U={};inv={}
    for k in range(H+11):
        for c in range(11):
            for g,(d,r,a,b) in enumerate(moves):
                if not tag(k,c,g):continue
                p=k,c,a;u=k+d[i],(c+r)%11,b
                assert p not in U and u not in inv
                U[p]=g;inv[u]=p
    E={p:{} for p in U if p[0]<=H}
    for p in E:
        k,c,a=p
        for g,(d,r,z,b) in enumerate(moves):
            if z!=a:continue
            t=k+d[i],(c+r)%11,b
            if t not in inv:continue
            q=inv[t]
            if q not in E:continue
            E[p][q]=minus(d,D[U[q]])
    return E
def check(E,safe):
    prev={v:{} for v in E}
    for u in E:
        for v,x in E[u].items():prev[v][u]=tuple(-e for e in x)
    for f,r in [(E,prev),(prev,E)]:
        ok={u for u in E if safe(u)}
        q=list(ok)
        for v in q:
            for u in r[v]:
                if u not in ok:ok.add(u);q.append(u)
        rem=set(E)-ok
        print('n',len(E),'good',len(ok),'remaining',len(rem),'levels',Counter(u[0]//10 for u in rem))
        for u in rem:
            walk={u:(0,0,0,0)};q=[u]
            for t in q:
                for v,x in f[t].items():
                    assert v in rem
                    p=plus(x,walk[t])
                    if v==u and any(p):print('loop',u,p);return
                    if v not in walk:walk[v]=p;q.append(v)
                    if v in walk and walk[v]!=p:
                        # check only if return exists
                        rev={u};qq=[u]
                        for w in qq:
                            for z in r[w]:
                                if z in rem and z not in rev:rev.add(z);qq.append(z)
                        if v in rev:print('nonzero',u,minus(walk[v],p));return
if __name__=='__main__':
    A=walls()
    for i in range(4):
        print('wall',i)
        check(wall(i,A),lambda p:p[0]>=110 and any(p[1:] in s for s in S[:2]))
