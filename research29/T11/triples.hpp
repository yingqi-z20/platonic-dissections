// Candidate local changes from the two nearly parallel walls 1 and 2.
struct Change{int z,a,b;};
template<class T> vector<Change> candidates(T &g,int phase){
    static const int raw[][10]={
        {4,6,9,1,-1,-9,-2,7,-2,-3},
        {7,6,-9,0,0,9,-19,0,19,0},
        {7,6,-9,0,0,9,-10,0,0,10},
        {7,6,-19,0,19,0,-10,0,0,10},
        {8,5,-9,-1,1,9,1,-1,-10,10},
        {8,5,-9,-1,1,9,-9,-1,9,1},
        {8,5,1,-1,-10,10,-9,-1,9,1},
        {8,10,0,-1,1,0,10,-1,-10,1},
        {8,10,10,-1,-10,1,-7,2,3,2},
        {10,4,1,-1,0,0,-10,0,10,0},
    };
    vector<Change> out;
    for(int t=0;t<(int)g.V.size();t++){
        auto x=g.V[t].x;
        for(int k:{1,2}){
            if(x[k]<4||x[k]>10)continue;
            int c=(x[1]+2*x[2]+3*x[3]+phase)%11;
            if(k==2)c=(13-c)%11;
            for(auto &r:raw)if(x[k]==r[0]&&c==r[1]){
                int a[4],b[4];bool ok=true;
                for(int j=0;j<4;j++){
                    a[j]=x[j]+r[2+(k==1?j:3-j)];
                    b[j]=x[j]+r[6+(k==1?j:3-j)];
                    if(min({int(x[j]),a[j],b[j]})<2)ok=false;
                }
                if(ok)out.push_back({t,g.id(a[0],a[1],a[2]),g.id(b[0],b[1],b[2])});
            }
        }
    }
    return out;
}
