#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
int id, t[13], e[13], s[13], b[13], z[13], u[13];
struct Word {
  int i, j, l, d, c;
};
vector<Word> F[45];
int C[45][13];
long stat[12], cnt1, cnt2;
long candidates;
void check(int eta, int mask, int r) {
  ++candidates;
  bool ok = true, ok2 = true;
  for (auto &P : F) {
    int A[3] = {};
    for (auto [i, j, l, d, c] : P)
      A[(6 + u[l] + d * (u[j] - u[i])) % 3] += c;
    if (A[0] != A[1] || A[0] != A[2])
      ok = false;
    if (A[0] % 3 || A[1] % 3 || A[2] % 3)
      ok2 = false;
    if (!ok && !ok2)
      return;
  }
  cnt1 += ok;
  cnt2 += ok2;
  cout << id << " " << eta << " " << mask << " " << ok << " " << ok2 << " ";
  for (int i = 2; i < 13; ++i)
    cout << u[i];
  cout << "\n";
}
void solve(int eta, int mask) {
  for (auto &f : F)
    f.clear();
  for (auto &r : C)
    fill(r, r + 13, 0);
  s[0] = s[1] = 1;
  z[0] = z[1] = 1;
  for (int i = 2; i < 13; ++i) {
    s[i] = 1 - 2 * ((mask >> (i - 2)) & 1);
    z[i] = s[i] * b[i];
  }
  for (int i = 2; i < 13; ++i)
    for (int j = 0; j < 13; ++j)
      for (int l = 0; l < 13; ++l)
        if (e[j] == e[l]) {
          int x = 14 + t[i] + t[j] - t[l];
          assert(0 <= x && x < 45);
          int d = eta * s[i] * s[l],
              c = e[i] * e[l] * s[j] * s[l] * z[l] * z[j] * z[i];
          F[x].push_back({i, j, l, d, c});
          C[x][l] += c;
          C[x][j] += c * d;
          C[x][i] -= c * d;
        }
  // first-order conditions at a third-power root reducing to 1
  for (auto &v : C)
    for (auto &x : v)
      x = (x % 3 + 3) % 3;
  int r = 0;
  int d[13] = {};
  for (int h = 2; h < 13; ++h) {
    int j = r;
    while (j < 45 && !C[j][h])
      ++j;
    if (j == 45)
      continue;
    swap(C[j], C[r]);
    d[h] = r + 1;
    if (C[r][h] == 2)
      for (int x = h; x < 13; ++x)
        C[r][x] = C[r][x] * 2 % 3;
    for (int i = r + 1; i < 45; ++i)
      if (C[i][h]) {
        int q = 3 - C[i][h];
        for (int x = h; x < 13; ++x)
          C[i][x] = (C[i][x] + q * C[r][x]) % 3;
      }
    ++r;
  }
  ++stat[11 - r];
  auto rec = [&](auto &&self, int h, bool nonzero) -> void {
    if (h < 2) {
      if (nonzero)
        check(eta, mask, r);
      return;
    }
    if (d[h]) {
      int w = 0;
      for (int j = h + 1; j < 13; ++j)
        w += C[d[h] - 1][j] * u[j];
      u[h] = (3 - w % 3) % 3;
      self(self, h - 1, nonzero);
    } else {
      for (int x = 0; x <= (nonzero ? 2 : 1); ++x) {
        u[h] = x;
        self(self, h - 1, nonzero || x);
      }
    }
  };
  rec(rec, 12, false);
}
int main() {
  while (cin >> id) {
    for (int i = 0; i < 13; ++i)
      cin >> t[i] >> e[i] >> b[i];
    assert(!t[0] && !t[1] && b[0] == 1 && b[1] == 1);
    for (int a : {1, -1})
      for (int j = 0; j < 2048; ++j)
        solve(a, j);
  }
  for (int i = 0; i < 12; ++i)
    if (stat[i])
      cerr << i << " " << stat[i] << "\n";
  cerr << candidates << " " << cnt1 << " " << cnt2 << endl;
}
