#include "base.hpp"
struct Gen:Data{
    int anchors[4]={},c[56]={};
    array<int,7> b{};
    vector<Word> central;
    long long stats[12]={};
    int lim=0;
    void run(int h){
        init(h,8);
        Word m=0;
        for(int i=0;i<4;i++){
            P q{};q[i]=d;
            int t=id(W,q);anchors[i]=t;c[t]=1;m|=1ULL<<t;
        }
        for(int i=0;i<nT;i++)if(!(support[i]&m))central.push_back(support[i]);
        gen(0,0,m);
        cerr<<"d "<<h<<" central "<<central.size()<<" counts";for(auto s:stats)cerr<<" "<<s;cerr<<endl;
    }
    void gen(int j,int first,Word mask){
        if(j==7){
            stats[0]++;
            for(auto x:central)if(!(mask&x))return;
            stats[1]++;
            for(int g=1;g<24;g++){
                array<int,7> t;for(int i=0;i<7;i++)t[i]=re[b[i]][g];
                sort(t.begin(),t.end());if(t<b)return;
            }
            stats[2]++;
            test(mask);
            return;
        }
        for(int k=first;k<nW;k++)if((1+c[k])*need<=nS){
            if(j&&b[j-1]>k)continue;
            b[j]=k;c[k]++;gen(j+1,k,mask|(1ULL<<k));c[k]--;
        }
    }
    void test(Word mask){
        int hi[12],lo[12]={},forced[56][12]={},mx=0;
        for(auto w=mask;w;w&=w-1)mx=max(mx,c[firstbit(w)]);
        for(int j=0;j<r;j++)hi[j]=mult[j]*120/mx;
        if(nS<need*mx)return;
        for(int i=0;i<nT;i++){
            Word s=support[i]&mask;assert(s);
            if(s&(s-1))continue;
            int q=firstbit(s),j=orb[pre[q][i]];
            lo[j]=max(lo[j],(++forced[q][j])*120/c[q]);
            if(lo[j]>hi[j])return;
        }
        stats[3]++;
        if(accumulate(lo,lo+r,0)>need*120)return;
        stats[4]++;
        for(int i=0;i<7;i++)cout<<b[i]<<(i==6?'\n':' ');
    }
};
int main(int argc,char**argv){
    assert(argc==2);Gen x;x.run(stoi(argv[1]));
}
