#pragma once
#include "../certificate/probe.hpp"
#include <deque>
using W=unsigned __int128;
W wide(int i){return W(1)<<i;}
int first(W x){assert(x);return U(x)?top(U(x)):64+top(U(x>>64));}
int sizew(W x){return pop(U(x))+pop(U(x>>64));}
struct Patterns {

  int c[3][48];
  W by[48]{},conflict[128]{}; U mask[128]{};
  int N = 0;

  Patterns(const Table &w) {
    for (int i = 0; i < 3; i++) {
      map<U, int> idx;
      for (int h = 0; h < 48; h++) {
        U s = w.b[i]->slot[h];
        if (!idx.count(s)) {
          assert(N < 128);
          idx[s] = N;
          mask[N] = s;
          for (U p = s; p; p &= p - 1)
            by[top(p)] |= wide(N);
          N++;
        }
        c[i][h] = idx.at(s);
      }
    }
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
struct Network {
  struct Port {
    int r;
    W slot;
  };
  const Matrix &m;
  const Patterns &p;
  vector<vector<Port>> incident;
  vector<signed char> value;
  vector<char> scheduled;
  vector<int> stack, queue;
  int nodes = 0;
  void schedule(int i) {
    if (!scheduled[i]) {
      queue.push_back(i);
      scheduled[i] = 1;
    }
  }
  bool setrow(int r, int b) {
    if (value[r] != -1)
      return value[r] == b;
    value[r] = b;
    stack.push_back(r);
    for (int i : m.rows[r].point)
      if (i >= 0)
        schedule(i);
    return true;
  }
  Network(const Matrix &m, const Patterns &p)
      : m(m), p(p), incident(m.pts.size()), value(m.rows.size(), -1),
        scheduled(m.pts.size()) {
    for (int j = 0; j < int(m.rows.size()); j++) {
      const Row &e = m.rows[j];
      if (e.h == 48)
        continue;
      for (int i = 0; i < 3; i++)
        if (e.point[i] >= 0)
          incident[e.point[i]].push_back({j, wide(p.c[i][e.h])});
    }
    for (int i = 0; i < int(m.pts.size()); i++)
      schedule(i);
    for (int r : m.preselected)
      setrow(r, 1);
  }
  bool revise(int id) {
    W maybe = 0, twice = 0, req = 0;
    const auto &L = incident[id];
    for (Port v : L) {
      if (value[v.r] == 0)
        continue;
      twice |= v.slot & maybe;
      maybe |= v.slot;
      if (value[v.r] == 1) {
        if (req & v.slot)
          return false;
        req |= v.slot;
      }
    }
    W yes = 0, always = ~W(0);
    p.status(req,maybe,yes,always);
    if (!m.interior[id] && !req)
      always = 0;
    else if (!yes)
      return false;
    for (Port v : L)
      if (value[v.r] == -1) {
        if ((v.slot & req) || !(v.slot & yes)) {
          if (!setrow(v.r, 0))
            return false;
        } else if (v.slot & always & ~twice) {
          if (!setrow(v.r, 1))
            return false;
        }
      }
    return true;
  }
  bool close() {
    while (!queue.empty()) {
      int id = queue.back();
      queue.pop_back();
      scheduled[id] = 0;
      if (!revise(id))
        return false;
    }
    return true;
  }
  void revert(int pos) {
    while (int(stack.size()) > pos) {
      value[stack.back()] = -1;
      stack.pop_back();
    }
    for (int i : queue)
      scheduled[i] = 0;
    queue.clear();
  }
  bool dfs(int cap, int range) {
    if (++nodes > cap)
      return true;
    if (!close())
      return false;
    int best = 10000, r = -1;
    for (int i = 0; i < min(int(incident.size()), range); i++) {
      W req = 0, maybe = 0;
      for (Port v : incident[i])
        if (value[v.r] != 0) {
          maybe |= v.slot;
          if (value[v.r] == 1)
            req |= v.slot;
        }
      if (!req && !m.interior[i])
        continue;
      W a = 0, b = ~W(0);
      p.status(req,maybe,a,b);
      if (a == req)
        continue;
      W s = b & ~req;
      if (!s)
        s = a & ~req;
      if (!s)
        continue;
      int count[128] = {};
      for (Port v : incident[i])
        if (value[v.r] < 0 && (v.slot & s))
          count[first(v.slot)]++;
      for (Port v : incident[i])
        if (value[v.r] < 0 && (v.slot & s)) {
          int score =
              count[first(v.slot)] + (!(v.slot & b) ? 4 : 0) + (i ? 2 : 0);
          if (score < best) {
            r = v.r;
            best = score;
          }
        }
      if (!i || best <= 4)
        break;
    }
    if (r < 0)
      return true;
    int old = stack.size();
    for (int v = 1; v >= 0; v--) {
      if (setrow(r, v) && dfs(cap, range))
        return true;
      revert(old);
    }
    return false;
  }
};
