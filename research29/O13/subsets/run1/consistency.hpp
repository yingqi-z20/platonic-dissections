#pragma once
#include "probe.hpp"
#include <deque>
struct Patterns {

  int c[3][48]{};
  U by[48]{}, mask[64]{};
  int N = 0;
  vector<U> states;
  Patterns(const Table &w) {
    for (int i = 0; i < 3; i++) {
      map<U, int> idx;
      for (int h = 0; h < 48; h++) {
        if(!(bit(h)&ALL))continue; U s = w.b[i]->slot[h];
        if (!idx.count(s)) {
          assert(N < 64);
          idx[s] = N;
          mask[N] = s;
          for (U p = s; p; p &= p - 1)
            by[top(p)] |= bit(N);
          N++;
        }
        c[i][h] = idx.at(s);
      }
    }
    assert(N<=56);
    for (int i=0;i<3;i++){
        U available=0;
        for(U y=ALL;y;y&=y-1)available|=bit(c[i][top(y)]);
        enumerate(ALL,0,available);
    }
  }
  void enumerate(U rem, U u,U avail) {
    if (!rem) {
      states.push_back(u);
      return;
    }
    for (U p = by[top(rem)]&avail; p; p &= p - 1) {
      int j = top(p);
      if (!(mask[j] & ~rem))
        enumerate(rem ^ mask[j], u | bit(j),avail);
    }
  }
};
struct Network {
  struct Port {
    int r;
    U slot;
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
          incident[e.point[i]].push_back({j, bit(p.c[i][e.h])});
    }
    for (int i = 0; i < int(m.pts.size()); i++)
      schedule(i);
    for (int r : m.preselected)
      setrow(r, 1);
  }
  bool revise(int id) {
    U maybe = 0, twice = 0, req = 0;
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
    U yes = 0, always = ~U(0);
    for (U x : p.states)
      if (!(x & ~maybe) && !(req & ~x)) {
        yes |= x;
        always &= x;
      }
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
      U req = 0, maybe = 0;
      for (Port v : incident[i])
        if (value[v.r] != 0) {
          maybe |= v.slot;
          if (value[v.r] == 1)
            req |= v.slot;
        }
      if (!req && !m.interior[i])
        continue;
      U a = 0, b = ~U(0);
      for (U x : p.states)
        if (!(x & ~maybe) && !(req & ~x)) {
          a |= x;
          b &= x;
        }
      if (a == req)
        continue;
      U s = b & ~req;
      if (!s)
        s = a & ~req;
      if (!s)
        continue;
      int count[64] = {};
      for (Port v : incident[i])
        if (value[v.r] < 0 && (v.slot & s))
          count[top(v.slot)]++;
      for (Port v : incident[i])
        if (value[v.r] < 0 && (v.slot & s)) {
          int score =
              count[top(v.slot)] + (!(v.slot & b) ? 4 : 0) + (i ? 2 : 0);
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
