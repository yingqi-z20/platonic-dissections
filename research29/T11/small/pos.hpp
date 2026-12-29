    // For a candidate with unknown orientation, the occupied part of any target
    // puts an upper bound on this new contribution. If there is only one
    // remaining orientation to choose there, it also puts a lower bound.
    struct Ban{Bit some,mid,high,all,need;};
    bool caps(const State &s,Ban (&ban)[11],Bit *extra,Bit *taken){
        for(int t=0;t<165;t++){
            unsigned q=site[t]&active;
            if(!q)continue;
            auto h=hit[t];
            Bit nn=h&(s.some|s.one),bb=h&(s.high|s.one),hh=h&(s.mid|s.one);
            bool full=((h&s.one)!=0)||((hh&(hh-1))!=0)||((dup[t]&hh)!=0);
            if(nn){
                for(unsigned z=q;z;z&=z-1){
                    int i=__builtin_ctz(z);
                    Bit a=Bit(1)<<pre[group[i]][t];
                    ban[i].all|=a;
                    if(hh)ban[i].high|=a;
                    if(bb)ban[i].mid|=a;
                    if(full)ban[i].some|=a,taken[i]|=a;
                }
            }
            if(!(q&(q-1))){
                int i=__builtin_ctz(q);
                if(left[i]!=1)continue;
                Bit a=Bit(1)<<pre[group[i]][t];
                auto remain=h&~s.zero;
                if(!remain)extra[i]|=a;
                else if(!(remain&(remain-1))&&!(dup[t]&remain)&&(remain&s.cut))
                    ban[i].need|=a;
            }
        }
        return true;
    }
    bool usable(const State &s,Ban b,Bit a,Bit t,int g){
        if(trans(maps[g],s.one)&b.all)return false;
        if(trans(maps[g],s.zero)&(a|b.need))return false;
        if(trans(maps[g],s.some)&t)return false;
        if(trans(maps[g],s.cut)&a)return false;
        if(trans(maps[g],s.mid)&b.mid)return false;
        if(trans(maps[g],s.high)&b.high)return false;
        return true;
    }
