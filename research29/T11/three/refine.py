from makeangles import *
def search(f,src,dest,lim=3800):
    lines=Path(f).read_text().splitlines()
    todo=[(int(t[0]),t[1]) for t in map(str.split,open(src+'.todo'))]
    cache={}
    before=time.time()
    with open(src) as inp,open(dest,'w') as out,open(dest+'.todo','w') as left:
        for i,code,nums,proof in readpaths(inp):
            l=lines[i];m,r=transform(parse(l)[0],code)
            t=unpack(nums,len(m))
            print('v',i,code,formatpoints(t),file=out)
            for row in proof:print(*row,0,file=out)
            key=(len(parse(l)[0]),code)
            if t not in cache.setdefault(key,[]):cache[key].append(t)
        for i,code in todo:
            l=lines[i];rays,H=parse(l)
            m,r=transform(rays,code)
            key=(len(rays),code)
            h=Facets(parse(l),m,shift=True)
            def convert(test):
                def vec(v):return tuple(sum(a*b for a,b in zip(h.decode(v),row)) for row in m)
                return tuple(tuple(vec(v) for v in x) for x in test)
            def find():
                for pts in cache.get(key,[]):
                    for idx in [(0,1,2),(1,0,2),(1,2,0)]:
                        u=tuple(tuple(x[j] for j in idx) for x in pts)
                        z=attempt(l,code,u)
                        if z:return 'cache',z
                seen=set()
                for kind,a in [(0,3),(1,4),(2,3),(3,3),(0,5),(1,6),(3,4),(2,6)]:
                    u=h.small(a,kind,lim)
                    if u in seen:continue
                    seen.add(u)
                    t=convert(u)
                    z=attempt(l,code,t,3)
                    if z:return f'{kind}-{a}',z
                return 'missing',None
            name,z=find()
            if z:
                T,p=z
                cache.setdefault(key,[]).insert(0,T)
                print('v',i,code,formatpoints(T),file=out)
                for row in p:print(row,file=out)
                out.flush()
            else:print(i,code,l,file=left,flush=True)
            print(i,code,name,len(z[0]) if z else '-',round(time.time()-before,3),flush=True)
if __name__=='__main__':search(*sys.argv[1:4],int(sys.argv[4]) if len(sys.argv)>4 else 3800)
