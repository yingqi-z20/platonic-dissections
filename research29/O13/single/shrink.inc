  // Keep the constraints that can still cut a proper face. A zero set
  // equal to another one is redundant for face incidence. For strict
  // supports only another strict support may cause it to be dropped.
  void shrink(){
    U all=~U(0),any=0;
    for(const auto &r:rays){all&=r.support;any|=r.support;}
    U keep=any&~all;
    for(int i=0;i<k;i++)if(keep&bit(i)){
      U cand=keep&~bit(i);
      if(strict&bit(i))cand&=strict;
      for(auto &r:rays)cand&=(r.support&bit(i))?r.support:~r.support;
      if(cand)keep&=~bit(i);
    }
    auto pack=[keep](U a){
       U r=0;int j=0;
       for(U x=keep;x;x&=x-1,j++)if(a&bit(top(x)))r|=bit(j);
       return r;
    };
    for(auto&r:rays)r.support=pack(r.support);
    strict=pack(strict);k=pop(keep);
    if(!strict&&k<63){
       strict=bit(k++);
       for(auto&r:rays)r.support|=strict;
    }
  }
