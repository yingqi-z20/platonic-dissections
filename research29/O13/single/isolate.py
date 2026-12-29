"""Expose a union of closed cones containing all still admissible parameters."""
from pathlib import Path
from stage20 import audit,write
D=Path(__file__).resolve().parent

def once(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)

def generate(folder):
    s=(D/'compact.hpp').read_text()
    s=once(s,'   bool dfs(','''   int leaves=0;
   set<array<long long,dim>> rays;
   bool record(const Cone &cone){
      ++leaves;
      assert(!cone.rays.empty());
      for(auto &v:cone.rays)rays.insert(v.w);
      return true;
   }
   bool dfs(''')
    s=once(s,'if(depth<=0||work>=budget)return true;', 'if(depth<=0||work>=budget)return record(cone);')
    s=once(s,'if(pick<0)return true;', 'if(pick<0)return record(cone);')
    s=once(s,'''       Mark m=pos();
       for(int b=0;b<2;b++){
           if(bound(pick,b)&&dfs(t,depth-1,budget,next))return true;
           rollback(m);
       }
       return false;''','''       Mark m=pos();
       bool any=false;
       for(int b=0;b<2;b++){
           if(bound(pick,b)&&dfs(t,depth-1,budget,next))any=true;
           rollback(m);
       }
       return any;''')
    (folder/'isolate.hpp').write_text(s)
    s=(D/'compact.cpp').read_text().replace('compact.hpp','isolate.hpp')
    s=once(s,'    for(auto &[base,ids]:groups){','''    assert(input.size()==1);
    int work=0,leaves=0;
    set<array<long long,dim>> rays;
    for(auto &[base,ids]:groups){''')
    s=once(s,'out.push_back(input[a]);','''out.push_back(input[a]);
       work=b.work;leaves=b.leaves;rays.swap(b.rays);
       assert(bool(leaves)==!out.empty());''')
    s=once(s,'    sort(out.begin(),out.end());','''    cout<<i<<" "<<k<<" "<<input[0]<<" "<<work<<" "<<leaves<<" "<<rays.size();
    for(auto &v:rays)for(int j=0;j<k;j++)cout<<" "<<v[j];
    cout<<endl;
    sort(out.begin(),out.end());''')
    s=s[:s.index('    if(!out.empty()){')]+'  }\n}\n'
    (folder/'isolate.cpp').write_text(s)

def todo():
    A,B=audit()
    L=sorted(A+B,key=lambda z:-len(z[1]))
    assert all(len(S)==1 for i,R,S in L)
    return L
if __name__=='__main__':
    generate(D)
    print(write(todo(),'i21_',4))
