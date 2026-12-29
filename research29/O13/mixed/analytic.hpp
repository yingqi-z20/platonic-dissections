#pragma once
#include "panel.hpp"
namespace panel {
using Int = long long;
using Big = __int128;
using Col = array<Int, 9>;
using Point = array<Int, 3>;
using Mat = array<V, 3>;
constexpr Int Bound = 10000000000LL;
struct Space {
  Col E[9]{};
  bool has[9]{};
  int n, rank = 0;
  Space(int n) : n(n) {}
  void push(Col x) {
    if (rank == n)
      return;
    // Reduced integer rows. Values checked at each operation.
    for (int j = 0; j < n; j++)
      if (has[j] && x[j])
        reduce(x, E[j], j);
    int k = 0;
    while (k < n && !x[k])
      k++;
    if (k == n)
      return;
    for (int j = 0; j < n; j++)
      if (has[j] && E[j][k])
        reduce(E[j], x, k);
    has[k] = true;
    E[k] = x;
    rank++;
  }
  void reduce(Col &x, const Col &y, int j) {
    Int a = x[j], b = y[j];
    Int g = gcd(a, b);
    a /= g;
    b /= g;
    g = 0;
    for (int k = 0; k < n; k++) {
      Big w = Big(b) * x[k] - Big(a) * y[k];
      assert(w > -(Big(1) << 62) && w < (Big(1) << 62));
      x[k] = Int(w);
      g = gcd(g, x[k]);
    }
    if (g > 1)
      for (int k = 0; k < n; k++)
        x[k] /= g;
    assert(x[j] == 0);
    for (Int v : x)
      assert(abs(v) <= Bound);
  }
  vector<Col> nullspace() const {
    vector<Col> out;
    for (int j = 0; j < n; j++)
      if (!has[j]) {
        Int d = 1;
        for (int i = 0; i < n; i++)
          if (has[i]) {
            Int a = E[i][i] / gcd(E[i][j], E[i][i]);
            Big z = Big(d / gcd(a, d)) * abs(a);
            assert(z <= Bound);
            d = Int(z);
          }
        Col x{};
        x[j] = d;
        for (int i = 0; i < n; i++)
          if (has[i]) {
            Big z = -Big(d) * E[i][j];
            assert(z % E[i][i] == 0 && z / E[i][i] <= Bound &&
                   z / E[i][i] >= -Bound);
            x[i] = Int(z / E[i][i]);
          }
        for (int i = 0; i < n; i++)
          if (has[i]) {
            Big w = 0;
            for (int k = 0; k < n; k++)
              w += Big(x[k]) * E[i][k];
            assert(w == 0);
          }
        out.push_back(x);
      }
    return out;
  }
};
struct Action {
  int d;
  Mat R[24]{};
  Action(int type) : d(type == 2 ? 2 : 3) {
    for (int h = 0; h < 24; h++) {
      auto v = G[to48[h]];
      int s = v[0] * v[1] * v[2] < 0 ? -1 : 1;
      for (int k = 0; k < d; k++) {
        int z = abs(v[k]) - 1;
        R[h][k][z] = (d == 2 ? 1 : (v[k] < 0 ? -1 : 1) * (type ? s : 1));
        if (d == 2)
          R[h][k][abs(v[2]) - 1]--;
      }
    }
    for (int h = 0; h < 24; h++)
      for (int g = 0; g < 24; g++)
        for (int i = 0; i < d; i++)
          for (int j = 0; j < d; j++) {
            int x = 0;
            for (int k = 0; k < d; k++)
              x += R[h][k][j] * R[g][i][k];
            assert(x == R[M[h][g]][i][j]);
          }
  }
};
struct Plane {
  const Action &rho;
  int d;
  Space S;
  int k = 0;
  Point left[24][9]{}, right_[24][9]{};
  void push(const Tern &x, int a = -1, int neg = -1) {
    for (int j = 0; j < d; j++) {
      Col y{};
      for (int i = 0; i < 3; i++) {
        for (W z = x[i]; z; z &= z - 1)
          for (int k = 0; k < d; k++)
            y[i * d + k] += rho.R[top(z)][j][k];
        if (i == a)
          for (int k = 0; k < d; k++)
            y[i * d + k] -= rho.R[neg][j][k];
      }
      S.push(y);
    }
  }
  Plane(const Patterns &p, const Action &rho) : rho(rho), d(rho.d), S(3 * d) {
    W done[3]{};
    for (Tern u : p.words) {
      push(u);
      for (int i = 0; i < 3; i++)
        for (W y = u[i] & ~done[i]; y; y &= y - 1) {
          int h = top(y);
          done[i] |= mark(h);
          for (W z = p.a[i].alts[h] ^ mark(h); z; z &= z - 1) {
            Tern t{};
            t[i] = mark(top(z));
            push(t, i, h);
          }
        }
    }
    auto E = S.nullspace();
    k = E.size();
    assert(k + S.rank == 3 * d);
    for (int h = 0; h < 24; h++)
      for (int i = 0; i < k; i++)
        for (int j = 0; j < d; j++) {
          left[h][i][j] = E[i][j];
          for (int r = 0; r < d; r++) {
            left[h][i][j] += E[i][d + r] * rho.R[h][j][r];
            right_[h][i][j] += E[i][2 * d + r] * rho.R[h][j][r];
          }
        }
  }
  bool fits(int a, int b) const {
    if (k < d)
      return true;
    Point u{};
    Big c[3]{};
    int r = 0;
    for (int i = 0; i < k; i++) {
      Point v{};
      for (int j = 0; j < d; j++)
        v[j] = left[a][i][j] + right_[b][i][j];
      if (!r) {
        if (v != Point{}) {
          u = v;
          r = 1;
        }
        continue;
      }
      if (r == 1) {
        c[2] = Big(u[0]) * v[1] - Big(u[1]) * v[0];
        if (d == 2) {
          if (c[2])
            return false;
          continue;
        }
        c[0] = Big(u[1]) * v[2] - Big(u[2]) * v[1];
        c[1] = Big(u[2]) * v[0] - Big(u[0]) * v[2];
        if (c[0] || c[1] || c[2])
          r++;
      } else if (c[0] * v[0] + c[1] * v[1] + c[2] * v[2])
        return false;
    }
    return true;
  }
};
struct Tests {
  Action lin{0}, twist{1}, plane{2};
  int mode;
  Tests(int i) : mode(i) {}
  vector<array<int, 2>> check(const Patterns &p) const {
    vector<array<int, 2>> y;
    int size = pop(p.a[1].all) * pop(p.a[2].all);
    Plane x(p, lin);
    for (W j = p.a[1].all; j; j &= j - 1)
      for (W u = p.a[2].all; u; u &= u - 1)
        if (x.fits(top(j), top(u)))
          y.push_back({top(j), top(u)});
    if (mode != 0 || int(y.size()) == size)
      return y;
    Plane z(p, plane), w(p, twist);
    for (W j = p.a[1].all; j; j &= j - 1)
      for (W u = p.a[2].all; u; u &= u - 1) {
        int a = top(j), b = top(u);
        if (z.fits(a, b) && w.fits(a, b) && !x.fits(a, b))
          y.push_back({a, b});
      }
    return y;
  }
};
} // namespace panel
