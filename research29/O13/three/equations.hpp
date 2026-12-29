#pragma once
#include "../mixed/analytic.hpp"
#include "../mixed/difference.hpp"
namespace jets {
using namespace panel;
// A coordinate basis for the image of a joint partition on a representation.
struct Image {
  const Action &r;
  int d;
  Space span;
  vector<Col> fixed, relation;
  Image(const Action &r) : r(r), d(r.d), span(3 * d) {}
  void put(Tern x, int block = -1, int human = -1) {
    for (int j = 0; j < d; j++) {
      Col col{};
      for (int i = 0; i < 3; i++) {
        for (W m = x[i]; m; m &= m - 1)
          for (int k = 0; k < d; k++)
            col[i * d + k] += r.R[top(m)][j][k];
        if (i == block)
          for (int k = 0; k < d; k++)
            col[i * d + k] -= r.R[human][j][k];
      }
      span.push(col);
    }
  }
  void read(const Patterns &p) {
    W done[3]{};
    for (auto x : p.words) {
      put(x);
      for (int i = 0; i < 3; i++)
        for (W m = x[i] & ~done[i]; m; m &= m - 1) {
          int h = top(m);
          done[i] |= mark(h);
          for (W z = p.a[i].alts[h] & ~mark(h); z; z &= z - 1) {
            Tern y{};
            y[i] = mark(top(z));
            put(y, i, h);
          }
        }
    }
    Space diag(d), diffs(2 * d);
    for (auto a : span.nullspace()) {
      Col w{};
      for (int i = 0; i < 3; i++)
        for (int j = 0; j < d; j++)
          w[j] += a[i * d + j];
      diag.push(w);
    }
    for (int i = 0; i < 3 * d; i++)
      if (span.has[i]) {
        Col w{};
        for (int j = 0; j < 2 * d; j++)
          w[j] = span.E[i][j + d] - span.E[i][j % d];
        diffs.push(w);
      }
    relation = diffs.nullspace();
    fixed = diag.nullspace();
    assert(int(fixed.size()) + diffs.rank == span.rank);
  }
};
struct TestsAtZero {
  int mode;
  Action g{0}, sg{1}, u{2};
  TestsAtZero(int mode) : mode(mode) {}
  static void restrictRows(Space &out, const Image &x, const Col &v, int kind) {
    // 0 identity, 1 vector pair terms, 2 diagonal to zero-sum, 3 zero-sum to
    // linear.
    for (const Col &e : x.relation) {
      Col y{};
      for (int i = 0; i < 2; i++)
        for (int j = 0; j < 3; j++) {
          Big n;
          int a = (j + 1) % 3, b = (j + 2) % 3;
          if (!kind)
            n = e[3 * i + j];
          else if (kind == 1)
            n = Big(e[3 * i + a]) * v[b] + Big(e[3 * i + b]) * v[a];
          else if (kind == 2)
            n = Big((j < 2 ? 3 * e[2 * i + j] : 0) - e[2 * i] - e[2 * i + 1]) *
                v[j];
          else
            n = Big(e[3 * i + j]) * (j < 2 ? v[j] : -v[0] - v[1]);
          assert(n <= Bound && n >= -Bound);
          y[i * 3 + j] = Int(n);
        }
      out.push(y);
    }
  }
  int determine(const Patterns &p, Space &out) const {
    Image x(g), y(sg), z(u);
    x.read(p);
    z.read(p);
    if (mode != 1)
      y.read(p);
    int a = x.fixed.size(), b = y.fixed.size(), c = z.fixed.size();
    if (!a && (mode != 0 || !b || !c))
      return -1;
    restrictRows(out, x, {}, 0);
    int initial = out.rank;
    if (a + c == 1) {
      if (a)
        restrictRows(out, z, x.fixed.front(), 2);
      else
        restrictRows(out, x, z.fixed.front(), 3);
    }
    if (a + b == 1) {
      if (!a)
        restrictRows(out, x, y.fixed.front(), 1);
      else
        restrictRows(out, mode == 1 ? x : y, x.fixed.front(), 1);
    }
    return initial;
  }
};
using Row = std::array<Int, 6>;
using Order = vector<Row>;
bool forcedSame(const Space &s) {
  bool diff[3]{};
  for (auto v : s.nullspace())
    for (int i = 0; i < 3; i++) {
      diff[0] |= v[i] != 0;
      diff[1] |= v[i + 3] != 0;
      diff[2] |= v[i] != v[i + 3];
    }
  return !diff[0] || !diff[1] || !diff[2];
}
Order normalized(const Space &s) {
  Order v;
  for (int r = 0; r < 6; r++)
    if (s.has[r]) {
      Row row{};
      Int g = 0;
      for (int i = 0; i < 6; i++)
        g = gcd(g, s.E[r][i]);
      for (int i = 0; i < 6; i++)
        row[i] = (s.E[r][r] < 0 ? -1 : 1) * (s.E[r][i] / g);
      v.push_back(row);
    }
  return v;
}
W narrow(U v) {
  W w = 0;
  for (; v; v &= v - 1) {
    int k = to24[top(v)];
    assert(k >= 0);
    w |= mark(k);
  }
  return w;
}
Patterns create(Seq s) {
  Patterns p(narrow(s[0]), narrow(s[1]), narrow(s[2]));
  for (int i = 0; i < 3; i++) {
    Tern t{};
    t[i] = 1;
    p.build(H ^ p.a[i].base, t, i);
  }
  assert(p.hull());
  return p;
}
} // namespace jets
