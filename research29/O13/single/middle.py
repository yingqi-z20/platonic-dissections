from isolate import *
def center(tmp):
    s=once((D/'margin.hpp').read_text(),'   set<vector<Sgn>> conditions;', (D/'center.inc').read_text()+'   set<vector<Sgn>> conditions;')
    (tmp/'mid.hpp').write_text(s)
    s=once((D/'compact.hpp').read_text(),'margin.hpp','mid.hpp')
    (tmp/'middle.hpp').write_text(s)
    s=once((D/'compact.cpp').read_text(),'compact.hpp','middle.hpp')
    (tmp/'middle.cpp').write_text(s)
def audit21():
    import tempfile
    from sample import records
    groups=[]
    with tempfile.TemporaryDirectory(dir=D) as dirname:
        folder=Path(dirname)
        L=todo()
        write(L,str(folder/'i21_'),4)
        for p in range(4):
            base=f'i21_{p}'
            assert (folder/(base+'.in')).read_bytes()==(D/(base+'.in')).read_bytes()
            old=list(records(open(base+'.in')))
            m=t=0
            for (i,R,S),res,log in zip(old,open(base+'.out'),open(base+'.log'),strict=True):
                j,k,g,v,l,n,*Z=map(int,res.split())
                assert (i,len(R),S)==(j,k,[g])
                assert len(Z)==n*k and (l>0)==bool(n)
                row=log.split()
                t+=1
                m+=int(l>0)
                assert row[:2]==list(map(str,[i,k])) and row[4:6]==[str(int(l>0)),f'{m}/{t}']
                if n:
                    W=[tuple(Z[z*k:(z+1)*k])for z in range(n)]
                    assert all(min(r)>=0 and max(r)>0 for r in W)
                    groups.append((i,R,S,W))
            print('batch',p,m,t,flush=True)
    print('pass',len(groups),len(L),flush=True)
    return groups
if __name__=='__main__':
    center(D)
    L=audit21()
    print(write([x[:3]for x in L],'i22_',4))
