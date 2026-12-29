    for(int i=0;i<N;i++)for(U x=mask[i];x;x&=x-1)conflict[i]|=by[top(x)];
  }
  bool visit(U rem,W chosen,W pool,W &any,W &all,int&fuel)const{
    if(!rem){any|=chosen;all&=chosen;return true;}
    if(--fuel<0)return false;
    W q=0;int n=129;
    for(U x=rem;x;x&=x-1){
       W v=pool&by[top(x)];
       if(!v)return true;
       if(sizew(v)<n){n=sizew(v);q=v;if(n==1)break;}
    }
    for(;q;q&=q-1){
       int a=first(q);
       if(!visit(rem^mask[a],chosen|wide(a),pool&~conflict[a],any,all,fuel))return false;
    }
    return true;
  }
  void status(W chosen,W pool,W&any,W&all)const{
    U rem=ALL;
    for(W x=chosen;x;x&=x-1){
       int a=first(x);
       if(mask[a]&~rem){any=0;all=0;return;}
       rem^=mask[a];pool&=~conflict[a];
    }
    any=0;all=~W(0);
    int fuel=45;
    if(!visit(rem,chosen,pool,any,all,fuel)){
       any=chosen|pool;all=chosen;
    }
  }
};
