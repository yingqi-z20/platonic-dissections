#pragma once
#include "../singleton/core.hpp"
namespace ten {
using namespace bigone;
struct Angular : Signs {
  Angular(int mode) : Signs(mode) {}
  bool accepts(W a, W b) const {
    int h = top(b);
    assert(pop(b) == 2);
    return passed(a | 0, h, top(b ^ mark(h)));
  }
  static bool broken(const Action &r, W a, int g, int h) {
    Mat m = r.R[g];
    for (int i = 0; i < r.d; i++)
      m[i][i]++;
    for (int i = 0; i < r.d; i++)
      for (int j = 0; j < r.d; j++)
        m[i][j] += r.R[h][i][j];
    for (W x = a; x; x &= x - 1)
      for (int i = 0; i < r.d; i++)
        for (int j = 0; j < r.d; j++)
          m[i][j] += r.R[top(x)][i][j];
    if (r.d == 2)
      return m[0][0] * m[1][1] == m[0][1] * m[1][0];
    int det = 0;
    for (int k = 0; k < 3; k++) {
      int i = (k + 1) % 3, j = (k + 2) % 3;
      det += m[0][k] * (m[1][i] * m[2][j] - m[1][j] * m[2][i]);
    }
    return det == 0;
  }
  bool passed(W a, int g, int h) const {
    return broken(natural, a, g, h) ||
           (mode == 0 && broken(plane, a, g, h) && broken(other, a, g, h));
  }
};
void fillten(const Fill &f, W rem, W a, set<W> &out) {
  if (!rem) {
    assert(pop(a) == 10);
    out.insert(a);
    return;
  }
  for (W p = f.possible[top(rem)]; p; p &= p - 1) {
    int i = top(p);
    if (!(f.tiles[i] & ~rem))
      fillten(f, rem ^ f.tiles[i], a | mark(i), out);
  }
}
W allowed(int j) {
  return j >= 0 ? sw[j] : j == -1 ? sw[0] | sw[2] : sw[1] | sw[3];
}
vector<W> sub(W x, int n) {
  vector<W> ans;
  for (W t = x; t; t = (t - 1) & x)
    if (pop(t) == n)
      ans.push_back(t);
  if (!n)
    ans.push_back(0);
  return ans;
}
vector<W> pairs24() {
  vector<W> ans;
  for (int i = 0; i < 24; i++)
    for (int j = 0; j < i; j++)
      ans.push_back(mark(i) | mark(j));
  return ans;
}
using Combo = pair<W, W>;
using Pool = map<W, set<W>>;
struct Item {
  string name;
  int x, y, z; // number of labels
  int a, b, c; // directions
  vector<int> sym;
  Pool get() const {
    auto A = allowed(a);
    auto Y = sub(allowed(b), y), Z = sub(allowed(c), z);
    map<W, set<W>> holes;
    for (W B : pairs24())
      for (W s : Y) {
        W w = 0;
        for (W t = B; t; t &= t - 1)
          w |= L(s, top(t));
        if (pop(w) != 2 * y)
          continue;
        for (W z0 : Z)
          if (!(w & z0))
            holes[w | z0].insert(B);
      }
    Pool tab;
    if (!x) {
      // Both ends forced. Two labels sharing a displacement return
      // to the same A position, so the two A translates must be disjoint.
      assert(y == 8 && z == 8 && b == -1 && c == -2);
      W u = 0;
      for (int j = 0; j < 24; j++)
        if (act(to48[j], V{1, 1, 0}) == V{1, 1, 0})
          u |= mark(j);
      assert(pop(u) == 2);
      int s = top(u ^ 1);
      for (W a0 = mark(10) - 1; a0 <= H;) {
        if (!(a0 & R(a0, s)))
          tab[a0] = holes.at(H);
        W j = a0 & -a0, k = a0 + j;
        a0 = k + (((a0 ^ k) / j) >> 2);
      }
      return tab;
    }
    for (auto &[D, B] : holes) {
      set<W> blocks;
      if (x == 2)
        for (W r = A; r; r &= r - 1)
          for (W s = r & (r - 1); s; s &= s - 1)
            fillten(Fill(top(r), top(s)), H ^ D, 0, blocks);
      if (x == 1)
        for (W r = A; r; r &= r - 1)
          blocks.insert(R(H ^ D, inv24[top(r)]));
      for (W a0 : blocks) {
        auto &loc = tab[a0];
        loc.insert(B.begin(), B.end());
      }
    }
    return tab;
  }
  void write(const Angular &stats, string where, bool save) const {
    auto tab = get();
    long long count = 0, kept = 0, good = 0;
    ofstream out;
    if (save)
      out.open(where + name + ".in");
    int maxd = 0;
    for (auto &[A, S] : tab) {
      vector<int> stab;
      count += S.size();
      maxd = max(maxd, int(S.size()));
      bool skip = false;
      for (int h : sym) {
        W z = twist(A, h);
        if (z < A) {
          skip = true;
          break;
        }
        if (z == A)
          stab.push_back(h);
      }
      if (skip)
        continue;
      for (W B : S) {
        if (any_of(stab.begin(), stab.end(),
                   [&](int h) { return twist(B, h) < B; }))
          continue;
        kept++;
        if (!stats.accepts(A, B))
          continue;
        good++;
        assert(pop(A) == 10);
        if (save)
          out << lift(A) << " " << lift(B) << " 1\n";
      }
    }
    assert(!save || out);
    cerr << stats.mode << " " << name << " " << tab.size() << " A " << maxd
         << " " << count << " " << kept << " " << good << " cpu "
         << double(clock()) / CLOCKS_PER_SEC << endl;
  }
};
vector<Item> items() {
  return {
      {"l0", 0, 8, 8, 0, -1, -2, fixSum()},
      {"l1", 2, 0, 4, -1, 0, -2, fixSum()},
      {"l2", 2, 2, 0, -1, -2, 0, fixSum()},
      {"l3", 1, 7, 0, -1, -2, 0, fixSum()},
      {"t0", 2, 1, 2, 0, 2, 4, {}},
      {"t1", 2, 1, 2, 0, 1, 2, {}},
      {"t2", 2, 1, 2, 0, 2, 1, {}},
      {"t3", 2, 1, 2, 2, 0, 1, {}},
      {"co", 2, 0, 4, 0, 0, 1, {}},
      {"ca", 2, 0, 4, 0, 0, 2, {}},
      {"bo", 2, 2, 0, 0, 1, 0, {}},
      {"ba", 2, 2, 0, 0, 2, 0, {}},
  };
}
} // namespace ten
