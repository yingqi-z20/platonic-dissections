from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'positions.cpp').read_text()
s=s.replace('    vector<Key> rowpos;', '    vector<Key> rowpos,varpos;\n    vector<int> vdepth; int pointer=0;')
s=s.replace('            bfs.push_back(w.first->second);','')
a=s.index('        int h=k.id;\n        for(int j')
b=s.index('        return i;',a)
s=s[:a]+'''        for(int&y:x.sites)y=-1;
        vdepth.push_back(d);varpos.push_back(k);
'''+s[b:]
s=s.replace('    void mark(int j,int v,int p){','''    int openrow(int j,int t){
        Key k=varpos[j];int h=k.id;
        int u=vertex({plusD(k.q,offset[t][h],-1),coset[t][h]},vdepth[j]+1);
        cols[j].sites[t]=u;
        return u;
    }
    void mark(int j,int v,int p){''')
s=s.replace('        for(int t:x.sites){','''        for(int a=0;a<3;a++){
            int t=x.sites[a];
            if(t<0&&v)t=openrow(j,a);
            if(t<0)continue;
''')
s=s.replace('            assert(i<0||cols[i].sites[kind[j]]==p);','''            if(i>=0){
                int &u=cols[i].sites[kind[j]];
                assert(u==-1||u==p);u=p;
                if(varpos[i].q==Pt{}&&G[h][0]==1&&cols[i].val<0)mark(i,1,-1);
            }''')
s=s.replace('j<4;j++)vertex({{},j},0);','j<4;j++)bfs.push_back(vertex({{},j},0));')
s=s.replace('                else return true;\n                build(p);','''                else{
                    while(pointer<int(cols.size())*3){
                        int t=pointer%3,j=pointer/3;pointer++;
                        if(cols[j].sites[t]>=0)continue;
                        p=openrow(j,t);
                        if(!rows[p].have)break;
                        p=-1;
                    }
                    if(p<0)return true;
                }
                build(p);''')
(D/'sparse.cpp').write_text(s)
