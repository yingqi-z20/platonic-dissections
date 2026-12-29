#pragma once
#include "../mixed/analytic.hpp"
#include "../mixed/difference.hpp"
#include <set>
namespace bigone {
using namespace panel;
struct Signs {
  Action natural{0}, other{1}, plane{2};
  int mode;
  Signs(int mode) : mode(mode) {}
  static bool singular(const Action &r, W a, int c) {
    Mat m = r.R[c];
    for (int i = 0; i < r.d; i++)
      m[i][i]++;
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
  bool passed(W a, int c) const {
    return singular(natural, a, c) ||
           (mode == 0 && singular(plane, a, c) && singular(other, a, c));
  }
};
// Enumerate A giving an exact filling of 22 orientations by A*r,A*s.
struct Fill {
  W tiles[24]{}, possible[24]{};
  Fill(int r, int s) {
    assert(r != s);
    for (int i = 0; i < 24; i++) {
      tiles[i] = mark(M[i][r]) | mark(M[i][s]);
      possible[M[i][r]] |= mark(i);
      possible[M[i][s]] |= mark(i);
    }
  }
  void rec(W rem, W a, set<W> &result) const {
    if (!rem) {
      assert(pop(a) == 11);
      result.insert(a);
      return;
    }
    for (W p = possible[top(rem)]; p; p &= p - 1) {
      int i = top(p);
      if (!(tiles[i] & ~rem))
        rec(rem ^ tiles[i], a | mark(i), result);
    }
  }
};
set<W> allA(W AA, W holes) {
  set<W> out;
  for (W x = AA; x; x &= x - 1)
    for (W y = x & (x - 1); y; y &= y - 1) {
      Fill f(top(x), top(y));
      for (W b = holes; b; b &= b - 1)
        for (W c = b & (b - 1); c; c &= c - 1)
          f.rec(H ^ mark(top(b)) ^ mark(top(c)), 0, out);
    }
  return out;
}
using One = pair<W, int>;
One moveBy(One x, int k) {
  return {twist(x.first, k), top(twist(mark(x.second), k))};
}
vector<int> fixSum() {
  vector<int> v;
  for (int h = 0; h < 48; h++)
    if (act(h, V{1, 1, 0}) == V{1, 1, 0})
      v.push_back(h);
  assert(v.size() == 4);
  return v;
}
void save(string path, const set<One> &items) {
  ofstream f(path);
  assert(f);
  for (auto [a, c] : items)
    f << lift(a) << " " << 1 << " " << lift(mark(c)) << "\n";
  assert(f);
}
} // namespace bigone
