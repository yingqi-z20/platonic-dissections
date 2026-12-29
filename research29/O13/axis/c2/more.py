from pathlib import Path
s=Path('joint.cpp').read_text().replace('#include <ctime>','#include <ctime>\n#include <fstream>\n#include <set>')
s=s.replace('bool search(const Terms&T,int best){','''bool smooth(int x){
 x=abs(x);if(!x)return false;
 for(int i=2;i<p&&x>1;i++)while(x%i==0)x/=i;
 return x==1;
}
bool search(const Terms&T,int best){''')
s=s.replace('    if(abs(f[h])>=p){++big;return true;}','''    if(abs(f[h])>=p){
       h=-1;
       for(int q=0;q<11;q++)if(smooth(f[q])&&(h<0||abs(f[h])>abs(f[q])))h=q;
       if(h<0){++big;return true;}
    }''')
s=s.replace(' int p_', ' int p_')
s=s.replace(' fill();',''' map<int,vector<int>> task;int id,g,count;
 ifstream f(argv[3]);
 while(f>>id>>g>>count)task[id].push_back(g);
 fill();''').replace('for(int g=0;g<4096;g++){','for(int g:task[idx]){')
s=s.replace('   int count=0;','   int count=0;')
s=s.replace('       for(auto&C:L)for(V x:C)for(int v:x){common=gcd(common,v);if(common==1)break;}','       for(auto&C:L){if(common==1)break;for(V x:C){if(common==1)break;for(int v:x){common=gcd(common,v);if(common==1)break;}}}')
Path('more.cpp').write_text(s)
