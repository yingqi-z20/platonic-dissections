#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;
using U = __uint128_t;
constexpr U ALL = 115901460998505ULL;
constexpr U bit(int i) { return U(1) << i; }
int top(U x) {
  assert(x);
  return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));
}
int pop(U x) { return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64)); }
using V = array<int, 3>;
using Seq = array<U, 3>;
using Trip = array<V, 3>;
constexpr int dim = 9;
using F = array<V, dim>;
using T = array<F, 3>;
V G[48];
int inv[48], pr[48][48];
int act(int h, int s) { return s > 0 ? G[h][s - 1] : -G[h][-1 - s]; }
V act(int h, V p) {
  V r;
  for (int i = 0; i < 3; i++)
    r[abs(G[h][i]) - 1] = G[h][i] > 0 ? p[i] : -p[i];
  return r;
}
U right(U x, int g) {
  U r = 0;
  for (; x; x &= x - 1)
    r |= bit(pr[top(x)][g]);
  return r;
}
void init() {
  V v = {1, 2, 3};
  int k = 0;
  do {
    for (int j = 0; j < 8; ++j) {
      V w = v;
      for (int i = 0; i < 3; i++)
        if (j >> i & 1)
          w[i] *= -1;
      G[k++] = w;
    }
  } while (next_permutation(v.begin(), v.end()));
  for (int i = 0; i < 48; i++)
    for (int j = 0; j < 48; j++) {
      V w = G[j];
      for (int &x : w)
        x = act(i, x);
      pr[i][j] = find(G, G + 48, w) - G;
      if (!pr[i][j])
        inv[i] = j;
    }
}
F add(F x, const F &y, int s = 1) {
  for (int j = 0; j < dim; j++)
    for (int l = 0; l < 3; l++)
      x[j][l] += s * y[j][l];
  return x;
}
F mapF(int h, F x) {
  for (auto &v : x)
    v = act(h, v);
  return x;
}
int norm(V x) { return abs(x[0]) + abs(x[1]) + abs(x[2]); }
int dot(V a, V b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
bool outside(F f) {
  for (int a : {1, -1})
    for (int b : {1, -1}) {
      bool neg = false, pos = false;
      for (auto &v : f) {
        int x = v[0] + a * v[1] + b * v[2];
        neg |= x < 0;
        pos |= x > 0;
      }
      if (pos && !neg)
        return true;
    }
  return false;
}
bool zero(const F &f) { return f == F{}; }
int depth(F f) {
  int x = 0;
  for (auto &v : f)
    x -= v[0];
  return x;
}
struct Block {
  U m, slot[48], by[48];
  int a;
  Block(U m) : m(m), a(pop(m)) {
    fill(by, by + 48, 0);
    for (int h = 0; h < 48; h++) {
      U s = slot[h] = right(m, h);
      for (U v = s; v; v &= v - 1)
        by[top(v)] |= bit(h);
    }
  }
};
struct Table {
  const Block *b[3];
  Seq S;
  Table(Seq s) : S(s) {
    static map<U, Block> M;
    for (int i = 0; i < 3; i++)
      b[i] = &M.try_emplace(s[i], s[i]).first->second;
  }
  U cover(int i, U m) const {
    U r = 0;
    for (; m; m &= m - 1) {
      U v = b[i]->slot[top(m)];
      if (v & r)
        return ALL + 1;
      r |= v;
    }
    return r;
  }
  // Enumerate subpartitions with each available block orientation represented
  // only once.
  bool fill(Seq allow, U need, int &budget) const {
    if (!need || --budget < 0)
      return true;
    int g = top(need);
    for (int i = 0; i < 3; i++) {
      U options = allow[i] & b[i]->by[g], s = 0;
      for (; options; options &= options - 1) {
        U d = b[i]->slot[top(options)];
        if (s == d)
          continue;
        s = d;
        if (!(s & ~need) && fill(allow, need ^ s, budget))
          return true;
      }
    }
    return false;
  }
  bool test(Seq allow, int i = -1, U force = 0, int cap = 100) const {
    U req = 0;
    if (i >= 0) {
      if (force & ~allow[i])
        return false;
      req = cover(i, force);
      if (req > ALL)
        return false;
      allow[i] = 0;
    }
    return fill(allow, ALL ^ req, cap);
  }
};
using Filter = vector<Table>;
struct Problem {
  T t;
  F d[3][3][48];
  Seq apex{};
  int ac;
  int range;
  Problem(T t, int ac) : t(t), ac(ac) {
    range = 0;
    for (int i = 0; i < 3; i++)
      for (int j = 0; j < 3; j++)
        for (int h = 0; h < 48; h++) {
          F f = mapF(inv[h], add(t[j], t[i], -1));
          d[i][j][h] = f;
          range = max(range, depth(f));
        }
    apex = pool({});
    if (ac == 4) {
      apex[1] = apex[2] = 0;
      for (int h = 0; h < 48; h++)
        if (G[h][0] != 1)
          apex[0] &= ~bit(h);
    } else if (ac) {
      for (int h = 0; h < 48; h++) {
        if (G[h][0] != 1)
          apex[0] &= ~bit(h);
        if (G[h][0] != ac)
          apex[2] &= ~bit(h);
      }
      apex[1] = 0;
    }
  }
  Seq pool(F q) const {
    Seq S{};
    for (int i = 0; i < 3; i++)
      for (int h = 0; h < 48; h++) {
        if (outside(add(q, d[i][(i + 1) % 3][h])) ||
            outside(add(q, d[i][(i + 2) % 3][h])))
          continue;
        S[i] |= bit(h)&ALL;
      }
    return S;
  }
  // A selected label at the apex forces that label at the neighbor.
  // Other labels at the neighbor are allowed, including other labels of the
  // same group.
  struct Check {
    int i, j;
    Seq allow;
    U fiber, maybe;
  };
  vector<Check> checks;
  void build() {
    for (int i = 0; i < 3; i++)
      for (int j = 0; j < 3; j++)
        if (i != j) {
          U rem = apex[i];
          for (; rem;) {
            int h = top(rem);
            F q = d[i][j][h];
            U fiber = 0;
            for (U r = rem; r; r &= r - 1)
              if (q == d[i][j][top(r)])
                fiber |= bit(top(r));
            rem ^= fiber;
            Seq A = pool(q);
            checks.push_back(Check{i, j, A, fiber, A[j] & ~fiber});
          }
        }
  }
  bool quick(const Table &w) const {
    Seq m = apex;
    if (!w.test(m))
      return false;
    for (auto &c : checks) {
      U options = c.fiber & m[c.i];
      if (!options)
        continue;
      if (ac && c.i == (ac == 4 ? 0 : 2)) {
        Seq allow = c.allow;
        U a = w.cover(c.j, options);
        if (a > ALL)
          return false;
        allow[c.j] = c.maybe;
        int budget = 100;
        if (!w.fill(allow, ALL ^ a, budget))
          return false;
      } else {
        U good = 0;
        for (U r = options; r; r &= r - 1) {
          int h = top(r);
          int cap = 80;
          if (w.fill(c.allow, ALL ^ w.b[c.j]->slot[h], cap))
            good |= bit(h);
        }
        m[c.i] &= ~(options ^ good);
      }
    }
    if (ac && pop(m[0]) < 4)
      return false;
    return w.test(m);
  }
};
// Nonnegative exact cover with group masks and optional inactivity.
// Column = (point,g), row = (label h, prototype position), or a whole inactive
// point.
struct Row {
  array<int, 3> point;
  int h;
};
struct Matrix {
  vector<Row> rows;
  vector<int> preselected;
  const Problem &b;
  vector<F> pts;
  vector<Seq> labels;
  vector<bool> interior;
  // d=1: all actual apex links. d>1: next links up to cutoff.
  Matrix(const Problem &b, int steps, int cutoff) : b(b) {
    map<F, int> id;
    pts.push_back({});
    id[{}] = 0;
    vector<int> dist{0};
    for (int l = 0; l < int(pts.size()); l++) {
      F q = pts[l];
      Seq m = l ? b.pool(q) : b.apex;
      labels.push_back(m);
      interior.push_back(!l || inside(q));
      if (dist[l] >= steps)
        continue;
      for (int i = 0; i < 3; i++)
        for (U r = m[i]; r; r &= r - 1) {
          int h = top(r);
          for (int j = 0; j < 3; j++)
            if (j != i) {
              F v = add(q, b.d[i][j][h]);
              if (l && depth(v) * 100 > b.range * cutoff)
                continue;
              if (id.emplace(v, int(pts.size())).second) {
                pts.push_back(v);
                dist.push_back(dist[l] + 1);
              }
            }
        }
    }
    int count = pts.size();

    for (int l = 0; l < count; l++) {

      for (int i = 0; i < 3; i++)
        for (U r = labels[l][i]; r; r &= r - 1) {
          int h = top(r);
          Row e{{-1, -1, -1}, h};
          bool ok = true;
          for (int j = 0; j < 3; j++) {
            auto iter = id.find(add(pts[l], b.d[i][j][h]));
            if (iter == id.end())
              continue;
            int u = iter->second;
            if (u < l || !(labels[u][j] & bit(h))) {
              ok = false;
              break;
            }
            e.point[j] = u;
          }
          if (!ok)
            continue;
          if (b.ac && l == 0 && i == (b.ac == 4 ? 0 : 2))
            preselected.push_back(rows.size());
          rows.push_back(e);
        }
      if (!interior[l])
        rows.push_back(Row{{l, -1, -1}, 48});
    }
  }
  bool inside(const F &q) const {
    for (int m = 0; m < dim; m++) {
      V v = q[m];
      if (v[0] + abs(v[1]) + abs(v[2]) > 0)
        return false;
    }
    for (int i = 0; i < 3; i++)
      for (int j = i + 1; j < 3; j++)
        for (auto h : G) {
          bool all = true;
          for (int m = 0; m < dim; m++) {
            V a = q[m], x = b.t[i][m], y = b.t[j][m];
            for (int k = 0; k < 3; k++)
              x[k] -= y[k];
            int val = 0;
            for (int k = 0; k < 3; k++)
              val += x[k] * (h[k] > 0 ? 1 : -1);
            int lhs = -a[0] + abs(a[1]) + abs(a[2]);
            if (lhs > val) {
              all = false;
              break;
            }
          }
          if (all)
            return true;
        }
    return false;
  }
};
