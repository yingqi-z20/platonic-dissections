from sample import *
def build(src='power'):
 s=Path(src+".hpp").read_text()
 s=s.replace("if(depth<=0||work>=budget)return true;","if(depth<=0||work>=budget){cerr<<\"limit \"<<work<<\" \"<<depth<<\" \"<<cone.k<<\" \"<<cone.rays.size()<<\" \"<<storage.size()<<\" \"<<trail.size()<<endl;return true;}")
 s=s.replace("if(pick<0)return true;",'''if(pick<0){
   cerr<<"fixed "<<work<<" "<<depth<<" "<<cone.k<<" "<<cone.rays.size()<<" "<<storage.size()<<" "<<trail.size()<<endl;
   if(detail)for(auto &o:cone.rays){
      cerr<<"ray ";
      for(int h=0;h<k;++h)cerr<<o.w[h]<<" ";
      for(int g=1;g<3;++g)for(int j=0;j<3;++j){
          long long z=0;for(int h=0;h<k;++h)z+=o.w[h]*b.t[g][h][j];
          cerr<<z<<" ";
      }
      cerr<<endl;
   }
   return true;
}''')
 Path("watch.hpp").write_text('bool detail=false;\n'+s)
 y=Path(src+".cpp").read_text().replace(src+".hpp","watch.hpp").replace('for(int a:ids)if(b.test(S[input[a]],steps,budget,a))out.push_back(input[a]);','for(int a:ids){cerr<<"table "<<input[a]<<" ";if(b.test(S[input[a]],steps,budget,a))out.push_back(input[a]);else cerr<<"clear "<<b.work<<endl;}').replace('init();','init();detail=argc>9;')
 Path("watch.cpp").write_text(y)
if __name__=='__main__':
 import sys
 build(*sys.argv[1:])
 with open('watch.in','w')as f:
    for j in range(4):
      K=list(records(open(f't{j}.out')))
      for i,R,S in sorted(K,key=lambda z:-len(z[2]))[:3]+K[:2]: save(i,R,S[:4],f)
