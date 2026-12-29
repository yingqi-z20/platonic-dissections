// Chains of alternating type changes, with an exact boundary restriction at commit.
#define POLISH_LIBRARY
#include "polish.cpp"
struct ShiftSearch:Polish{
    vector<int> queue;
    int paths[24],touched_count;
    int nextvar(int u,int len,int n,int limit){
        auto note=[&](int x){
            if(V[x].fixed>=0||V[x].type!=V[u].type||when[x]==turn)return;
            if(find(paths,paths+len,x)!=paths+len)return;
            when[x]=turn;if(!score[x]++)touched.push_back(x);
        };
        for(int i=n;i<int(queue.size());i++){
            int p=queue[i];if(!freep(p))continue;
            int cnt=min(limit,reach(p,limit,false));
            turn++;
            for(int j=0;j<cnt;j++){
                int a=que[j];note(a/11);
                for(int c=0;c<deg(a);c++){
                    int b=neighbor(a,c);if(b>=0&&mate[b]==OFF)note(b/11);
                }
            }
        }
        int best=-1,z=-1,hits=0;
        int noise=rnd(4)==0;
        for(int v:touched){
            int x=noise?1:score[v];
            if(x>best){best=x;z=v;hits=1;}
            else if(x==best&&rnd(++hits)==0)z=v;
        }
        resetlists();return z;
    }
    void flip(int u,int limit){
        Site &p=V[u];int k=p.type;p.type^=1;
        int first=queue.size();
        for(int a=11*u;a<11*u+11;a++){
            if(side(a)==k){
                int b=mate[a];
                if(b>=0){queue.push_back(b);set(b,-2);}
                set(a,OFF);
            }else {queue.push_back(a);set(a,-2);}
        }
        int n=queue.size()-first;
        for(int j=n;j>0;j--){
            int h=first+j-1;swap(queue[h],queue[first+rnd(j)]);
            reach(queue[h],limit,true);
        }
    }
    int trychain(int steps,int limit,int allowance){
        int g=gaps();
        int k=rnd(total()+hc())>=count(0)+h(0);
        int p=h(k)&&rnd(4)?hard[k][rnd(h(k))]:holes[k][rnd(count(k))];
        int u=aim(k,p,tabu);
        int cnt=0;queue.clear();
        while(u>=0&&cnt<steps){
            int q0=queue.size();paths[cnt++]=u;
            flip(u,limit);
            int diff=(gaps()-g)/11;
            if(diff<=allowance){
                int a=logM.size(),b=logH.size();bool ok=true;
                for(int x:queue)if(freep(x)&&!port(x)){
                    route(x,limit*3,false);
                    if(freep(x)){ok=false;break;}
                }
                if(ok){
                    commit();tabu=paths[0];return cnt;
                }
                rollback(a,b);
            }
            if(cnt>=steps||diff>6)break;
            u=nextvar(u,cnt,q0,rnd(4)?3:12);
        }
        undo();
        for(int j=0;j<cnt;j++)V[paths[j]].type^=1;
        return 0;
    }
    void runQ(const string&name,int duration,int limit){
        score.resize(M);when.resize(M);
        assert(!un(0)&&!un(1));int best=1e9;double next=0,t0=sec();
        long long step=0,multi=0,single=0;
        for(int epoch=0;;epoch++){
            if(epoch%3==0)greedy(epoch%45?limit:limit*10);
            bool finish=duration<0?epoch>=-duration:sec()-t0>=duration;
            if(finish||sec()-t0>=next||!total()){
                cerr<<"epoch "<<epoch<<" t "<<sec()-t0<<" steps "<<step<<" single "<<single<<" multi "<<multi<<" A "<<count(0)<<" B "<<count(1)<<" hard "<<h(0)<<" "<<h(1)<<" gaps "<<gaps()<<"\n";
                if(gaps()<best){output(name+".best");best=gaps();}
                next=sec()-t0+4;
            }
            if(finish||!total())break;
            for(int i=0;i<8192&&total();i++,step++){
                int moves=1+rnd(rnd(5)?3:9);
                int allow=rnd(3)?-1:epoch%50<40?0:(rnd(15)?0:1);
                int res=trychain(moves,limit*(rnd(14)?1:8),allow);
                single+=res==1;multi+=res>1;
            }
        }
        global(60);drain(0);drain(1);assert(!un(0)&&!un(1));
        output(name+".last");cerr<<"final "<<gaps()<<"\n";
    }
};
int main(int argc,char**argv){
    assert(argc>=8);cin.tie(nullptr);ios::sync_with_stdio(false);
    ShiftSearch p;p.build(stoi(argv[1]),argv[2]);p.open(stoi(argv[4]),stoi(argv[5]),stoi(argv[7]));
    if(argc>8)rnd.x=stoi(argv[8]);p.runQ(argv[3],stoi(argv[6]),stoi(argv[7]));
}
