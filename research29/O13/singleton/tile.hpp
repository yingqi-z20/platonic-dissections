#pragma once
#include "probe.hpp"
#include <ctime>
#include <fstream>
#include <memory>
namespace singles {
struct Duplex {
  U slots[48]{};
  int c;
  struct Pair {
    U row, places;
  };
  vector<Pair> list;
  Duplex(Seq sets) : c(top(sets[2])) {
    assert(pop(sets[0]) == 11 && sets[1] == 1 && pop(sets[2]) == 1);
    for (U x : sets)
      assert(!(x & ~ALL));
    list.push_back({0, 0});
    for (U x = ALL; x; x &= x - 1) {
      int i = top(x);
      slots[i] = right(sets[0], i);
      list.push_back({bit(i), slots[i]});
      for (U y = ALL & (bit(i) - 1); y; y &= y - 1) {
        int j = top(y);
        if (!(slots[i] & slots[j]))
          list.push_back({bit(i) | bit(j), slots[i] | slots[j]});
      }
    }
    assert(list.size() > 25);
  }
  // B and C are expressed in output coordinates, A in labels.
  bool support(Seq &can, Seq &must, bool required) const {
    U never = must[1] | must[2];
    if (must[1] & must[2])
      return false;
    U need = ALL ^ (can[1] | can[2]);
    Seq some{}, every{ALL, ALL, ALL};
    bool ok = false;
    for (auto [x, s] : list) {
      if ((x & ~can[0]) || (must[0] & ~x) || (s & never) || (need & ~s))
        continue;
      ok = true;
      U a = can[1] & ~s & ~must[2], b = can[2] & ~s & ~must[1];
      some[0] |= x;
      some[1] |= a;
      some[2] |= b;
      every[0] &= x;
      every[1] &= a & ~b;
      every[2] &= b & ~a;
      if (some == can && every == must)
        return true;
    }
    if (!required && !must[0] && !never)
      every = {};
    else if (!ok)
      return false;
    can = some;
    must = every;
    return true;
  }
};
struct Sites {
  struct Link {
    int r, i, h;
  };
  const Matrix &m;
  vector<vector<Link>> inc;
  Sites(const Matrix &m) : m(m), inc(m.pts.size()) {
    for (int r = 0; r < int(m.rows.size()); r++) {
      auto e = m.rows[r];
      if (e.h == 48)
        continue;
      for (int i = 0; i < 3; i++)
        if (e.point[i] >= 0)
          inc[e.point[i]].push_back({r, i, e.h});
    }
  }
  vector<signed char> state;
  vector<char> dirty;
  vector<int> trail, que;
  int nodes;
  void set(int r, int b) {
    assert(state[r] < 0);
    state[r] = b;
    trail.push_back(r);
    for (int p : m.rows[r].point)
      if (p >= 0 && !dirty[p]) {
        dirty[p] = 1;
        que.push_back(p);
      }
  }
  void back(int n) {
    while (int(trail.size()) > n) {
      state[trail.back()] = -1;
      trail.pop_back();
    }
    for (int i : que)
      dirty[i] = 0;
    que.clear();
  }
  bool update(int p, const Duplex &t) {
    Seq a{}, b{};
    for (auto [r, i, h] : inc[p])
      if (state[r] != 0) {
        U w = bit(i == 2 ? pr[t.c][h] : h);
        a[i] |= w;
        if (state[r] > 0)
          b[i] |= w;
      }
    if (!t.support(a, b, m.interior[p]))
      return false;
    for (auto [r, i, h] : inc[p])
      if (state[r] < 0) {
        U w = bit(i == 2 ? pr[t.c][h] : h);
        if (!(a[i] & w))
          set(r, 0);
        else if (b[i] & w)
          set(r, 1);
      }
    return true;
  }
  bool dfs(const Duplex &t, int budget, int next, int left) {
    if (++nodes > budget)
      return true;
    while (next < int(inc.size()) || !que.empty()) {
      int p;
      if (que.empty())
        p = next++;
      else {
        p = que.back();
        que.pop_back();
        dirty[p] = 0;
      }
      if (!update(p, t))
        return false;
    }
    if (!left)
      return true;
    int row = -1, best = 99999;
    for (int p = 0; p < int(inc.size()); p++) {
      int a = -1, b = -1, na = 0, n = 0;
      bool active = m.interior[p];
      for (auto [r, i, h] : inc[p]) {
        if (state[r] == 1)
          active = true;
        if (state[r] < 0) {
          if (!i) {
            a = r;
            na++;
          }
          b = r;
          n++;
        }
      }
      if (!active || !n)
        continue;
      int cost = na ? min(na + 1, n) : n + 4;
      if (cost < best) {
        best = cost;
        row = na ? a : b;
      }
      if (!p || best <= 3)
        break;
    }
    if (row < 0)
      return true;
    int old = trail.size();
    for (int b = 1; b >= 0; b--) {
      set(row, b);
      if (dfs(t, budget, next, left - 1))
        return true;
      back(old);
    }
    return false;
  }
  bool check(const Duplex &t, int budget, int lev) {
    nodes = 0;
    state.assign(m.rows.size(), -1);
    dirty.assign(inc.size(), 0);
    que.clear();
    trail.clear();
    return dfs(t, budget, 0, lev);
  }
};
} // namespace singles
