#pragma once
#include "equations.hpp"
#include <bitset>
namespace jets {
constexpr int N = 7504;
using Cover = bitset<N>;
using Rays = vector<Trip>;
bool canUse(const Rays &R, int dest, int i, int h) {
  for (int k = 0; k < 3; k++)
    if (k != i)
      for (int a : {-1, 1})
        for (int b : {-1, 1}) {
          bool pos = false, neg = false;
          for (auto &t : R) {
            V x{};
            for (int j = 0; j < 3; j++)
              x[j] = t[k][j] - t[i][j];
            x = act(inv[to48[h]], x);
            for (int j = 0; j < 3; j++)
              x[j] += t[dest][j];
            int w = x[0] + a * x[1] + b * x[2];
            if (w < 0) {
              neg = true;
              break;
            }
            pos |= w > 0;
          }
          if (!neg && pos)
            return false;
        }
  return true;
}
struct TestsBySlot {
  int dest;
  Cover yes[3][24]{};
  map<W, Cover> need, merged[3], match;
  TestsBySlot(int dest) : dest(dest) {}
  void put(const Rays &R, int number) {
    W force = 0;
    for (W x = sw[0]; x; x &= x - 1) {
      int h = top(x);
      bool eq = true;
      for (auto &t : R)
        if (act(to48[h], t[dest]) != t[dest]) {
          eq = false;
          break;
        }
      if (eq)
        force |= mark(h);
    }
    assert(force & 1);
    need[force].set(number);
    for (int i = 0; i < 3; i++)
      for (int j = 0; j < 24; j++)
        if (canUse(R, dest, i, j))
          yes[i][j].set(number);
  }
  const Cover &some(int i, W slot) {
    if (!(slot & (slot - 1)))
      return yes[i][top(slot)];
    auto [it, fresh] = merged[i].try_emplace(slot);
    if (fresh)
      for (W x = slot; x; x &= x - 1)
        it->second |= yes[i][top(x)];
    return it->second;
  }
  Cover check(const Patterns &p) {
    const auto &g = p.a[dest];

    vector<pair<W, const Cover *>> forced;
    for (auto &[m, keys] : need) {
      W w = 0;
      for (W v = m; v; v &= v - 1)
        w |= mark(g.slot[top(v)]);
      if (pop(w) == pop(m))
        forced.push_back({w, &keys});
    }
    Cover accept;
    for (auto x : p.words)
      for (W m = x[dest]; m; m &= m - 1)
        for (W r = g.alts[top(m)]; r; r &= r - 1) {
          int h = inv24[top(r)];
          W v = 0;
          for (W a = x[dest]; a; a &= a - 1)
            v |= mark(g.slot[M[top(a)][h]]);
          Cover ok;
          for (auto [z, y] : forced)
            if (!(z & ~v))
              ok |= *y;
          for (int i = 0; i < 3; i++)
            for (W a = x[i]; a; a &= a - 1) {
              int j = M[top(a)][h];
              ok &= some(i, p.a[i].alts[p.a[i].slot[j]]);
            }
          accept |= ok;
          if (accept.all())
            return accept;
        }
    return accept;
  }
};
struct Region {
  vector<Rays> cones;
  TestsBySlot B{1}, C{2};
  map<Row, Cover> cache;
  map<Trip, Cover> use;
  Region(const char *file) {
    ifstream in(file);
    int i, k;
    while (in >> i >> k) {
      assert(int(cones.size()) == i && k > 0 && k <= 9);
      Rays R(k);
      for (auto &r : R) {
        for (auto &v : r)
          for (int &x : v)
            in >> x;
        assert(in && r[0] == V{});
        use[r].set(i);
      }
      cones.push_back(R);
      B.put(R, i);
      C.put(R, i);
    }
    assert(in.eof() && int(cones.size()) == N);
  }
  const Cover &allowed(const Row &r) {
    auto [it, fresh] = cache.try_emplace(r);
    if (fresh) {
      Cover pos, neg;
      for (auto &[q, ord] : use) {
        Int w = 0;
        for (int i = 0; i < 6; i++)
          w += r[i] * q[i / 3 + 1][i % 3];
        if (w > 0)
          pos |= ord;
        if (w < 0)
          neg |= ord;
      }
      it->second = ~(pos ^ neg);
    }
    return it->second;
  }
  Cover check(const Patterns &p) { return B.check(p) & C.check(p); }
};
} // namespace jets
