#pragma once
#include "lift.hpp"
namespace post {
struct Sum {
  int p[3][3]{}, g[3][3]{}, s[3][3]{};
  Sum(U m = 0) {
    for (; m; m &= m - 1) {
      auto v = G[top(m)];
      int e = v[0] * v[1] * v[2] > 0 ? 1 : -1;
      for (int j = 0; j < 3; j++) {
        int i = abs(v[j]) - 1, t = v[j] > 0 ? 1 : -1;
        p[i][j]++;
        g[i][j] += t;
        s[i][j] += e * t;
      }
    }
  }
};
int det(const int p[3][3], const int q[3][3], bool shift = false) {
  int v[3][3];
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 3; j++)
      v[i][j] = p[i][j] + (shift && i < 2 ? -1 : 1) * q[i][j];
  int d = 0;
  for (int k = 0; k < 3; k++) {
    int i = (k + 1) % 3, j = (k + 2) % 3;
    d += v[0][k] * (v[1][i] * v[2][j] - v[1][j] * v[2][i]);
  }
  return d;
}
bool need(const Sum &x, const Sum &y) {
  return !det(x.p, y.p) && !det(x.s, y.s) && det(x.g, y.g);
}
struct Direction {
  int n;
  int row[48][12], power[12];
  Direction(vector<V> dirs) {
    n = dirs.size();
    assert(n <= 12);
    for (int i = 0; i < n; i++) {
      auto v = dirs[i];
      power[i] = v[0] + v[1] + 2;
      assert(power[i] >= 0 && power[i] <= 4);
      for (int g = 0; g < 48; g++) {
        row[g][i] = find(dirs.begin(), dirs.end(), act(g, v)) - dirs.begin();
        assert(row[g][i] < n);
      }
    }
  }
  bool check(U a, U b, int value) const {
    constexpr int P = 1009;
    int M[12][13]{}, p[5] = {1};
    for (int i = 1; i <= 4; i++)
      p[i] = p[i - 1] * value % P;
    for (int j = 0; j < n; j++) {
      for (U x = a; x; x &= x - 1)
        M[row[top(x)][j]][j] += p[2];
      for (U x = b; x; x &= x - 1) {
        int r = row[top(x)][j];
        M[r][j] += p[power[r]];
      }
      M[j][n] = 1;
    }
    int rank = 0;
    for (int j = 0; j <= n; j++) {
      int k = rank;
      while (k < n && !(M[k][j] % P))
        k++;
      if (k == n)
        continue;
      if (++rank == n)
        return false;
      swap(M[k], M[rank - 1]);
      for (int i = rank; i < n; i++) {
        int a = M[rank - 1][j] % P, b = M[i][j] % P;
        if (b)
          for (int l = j + 1; l <= n; l++)
            M[i][l] = (a * M[i][l] - b * M[rank - 1][l]) % P;
      }
    }
    return true;
  }
};
struct Views {
  Direction axes{{V{1, 0, 0}, V{-1, 0, 0}, V{0, 1, 0}, V{0, -1, 0}, V{0, 0, 1},
                  V{0, 0, -1}}};
  Direction face{{V{1, 1, 1}, V{1, 1, -1}, V{1, -1, 1}, V{1, -1, -1},
                  V{-1, 1, 1}, V{-1, 1, -1}, V{-1, -1, 1}, V{-1, -1, -1}}};
  Direction edge{vector<V>(D.begin(), D.end())};
  bool check(U a, U b) const {
    for (auto f : {&axes, &face, &edge})
      for (int u : {2, 3})
        if (!f->check(a, b, u))
          return false;
    return true;
  }
};
} // namespace post
