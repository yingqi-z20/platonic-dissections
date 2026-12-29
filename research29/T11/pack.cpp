// Store just the requested vertex and a margin of seven sites.
#include <array>
#include <cassert>
#include <fstream>
#include <string>
using namespace std;
int main(int argc,char**argv){
    if(argc!=6)return 2;
    int n=stoi(argv[1]),v=stoi(argv[2]),r=stoi(argv[3]);
    ifstream f(argv[4]);ofstream g(argv[5]);
    assert(f&&g);
    g<<"@ "<<n<<" "<<v<<" "<<r<<"\n";
    int k=0;
    for(int a=0;a<=n;a++)for(int b=0;b<=n-a;b++)for(int c=0;c<=n-a-b;c++){
        array<int,4>x={a,b,c,n-a-b-c};
        char s[3];f>>s[0];if(s[0]!='.')f>>s[1]>>s[2];assert(f);
        if(n-x[v]>r+7)continue;
        g<<s[0];if(s[0]!='.')g<<s[1]<<s[2];
        if(++k%100==0)g<<'\n';
    }
    assert(k==(r+8)*(r+9)*(r+10)/6);
}
