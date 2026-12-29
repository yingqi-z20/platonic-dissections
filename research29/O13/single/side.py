from pathlib import Path
from reach import D,generate
def make(folder=D):
    generate(folder)
    # A common infinitesimal vector adds a final parameter to each face.
    a=(folder/'radius100.hpp').read_text()
    a=a.replace('    auto v=fg(q);','    auto v=fg(q);for(int a=0;a<4;a++)v[a][k-1]=step[a];')
    a=a.replace('    if(mx(s)<=0)return true;','''    // The final coordinate epsilon is positive and arbitrarily small.
    int a=0,b=0;
    for(int x=0;x<k-1;x++){a|=s[x]<0;b|=s[x]>0;}
    if(a!=b)return a;
    if(mx(s)<=0)return true;''')
    a=a.replace('struct Signs{','int step[4]={-3,-1,-1,1};\nstruct Signs{')
    (folder/'tilt.hpp').write_text(a)
    a=(folder/'reach.hpp').read_text().replace('radius100.hpp','tilt.hpp')
    a=a.replace('      vector<int>K;','      vector<int>K,E;int cls[48];')
    a=a.replace('if(G[h][0]==1)K.push_back(h);','if(G[h][0]==1){E.push_back(h);if(act(h,V{-1,1,1})==V{-1,1,1})K.push_back(h);}')
    a=a.replace('assert(K.size()==8);','assert(K.size()==2);for(int h=0;h<48;h++)cls[h]=min(h,pr[h][K[1]]);')
    a=a.replace('for(int h:K){','for(int h:E){')
    a=a.replace('keyunused','keyunused')
    a=a.replace('Key z{G[h][0],','Key z{cls[h],')
    a=a.replace('info.required=p==0||(maybe&&need.empty())||helper.inside(q);','info.required=maybe&&need.empty();')
    a=a.replace('Seq pool=p?b.pool(q):b.apex;','Seq pool=p?b.pool(q):Seq{};')
    a=a.replace('&&!(b.apex[j]&bit(h))','')
    a=a.replace('assert(seed>=0&&node[0].ports.size()==8);','assert(seed<0&&node[0].ports.empty());')
    a=a.replace('      if(!setval(seed,1))return false;','')
    a=a.replace('for(int w=1;w<=3;w++){','for(int w=1;w<=6;w++){')
    a=a.replace('if(w==3)pt[j][1]=v[j]/2;', 'if(w>=3)pt[j][1+(w-3)/2]=(w%2?1:-1)*v[j]/2;')
    assert 'setval(seed' not in a and 'Key z{cls' in a
    (folder/'side.hpp').write_text(a)
    a=(folder/'reach.cpp').read_text().replace('reach.hpp','side.hpp')
    a=a.replace('k,base,ids,caps','k+1,base,ids,caps').replace('assert(k<=dim)','assert(k<dim)')
    (folder/'side.cpp').write_text(a)
if __name__=='__main__':make()
