// Hashing only accelerates lookup. All matches compare the complete key.
struct Finger {
  uint64_t operator()(const F&f, int vertex=0)const {
     uint64_t h=vertex;
     for(const auto&v:f)for(int x:v)h=h*0x9e3779b97f4a7c15ULL+uint64_t(x);
     h=(h^(h>>32))*0xbf58476d1ce4e5b9ULL;
     h=(h^(h>>27))*0x94d049bb133111ebULL;
     return h^(h>>31);
  }
};
template<int N> struct Small {
   int a[N]{},size_=0;
   Small()=default;
   Small(const vector<int>&v){for(int x:v)push_back(x);}
   int front()const{return a[0];}
   int back()const{return a[size_-1];}
   const int*begin()const{return a;}
   const int*end()const{return a+size_;}
   int size()const{return size_;}
   bool empty()const{return !size_;}
   void push_back(int v){assert(size_<N);a[size_++]=v;}
};
struct Index {
   struct Entry { int code,next; uint32_t tag; };
   vector<Entry> slots;
   vector<int> heads;
   const Problem& b;
   const vector<F>& pts;
   Index(const Problem&w,const vector<F>& p,int n):b(w),pts(p){
      int k=1024;
      while(k<12*n)k*=2;
      heads.assign(k,-1);slots.reserve(18*n);
   }
   int find(int vertex, const F&q,int p,int code){
       uint64_t key=Finger{}(q,vertex);
       int&first=heads[key&(heads.size()-1)];
       uint32_t sig=uint32_t(key>>32);
       for(int t=first;t>=0;t=slots[t].next){
           const auto &r=slots[t];
           if(r.tag!=sig)continue;
           int h=r.code%48,g=r.code/48%3,u=r.code/144;
           if(G[h][0]==vertex&&add(mapF(h,pts.at(u)),b.t[g],-1)==q)return t;
       }
       assert(p<1000000&&code>=0&&code<144);
       slots.push_back({p*144+code,first,sig});
       first=int(slots.size())-1;
       return first;
   }
};
