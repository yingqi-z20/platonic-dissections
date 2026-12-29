#include <algorithm>
#include <array>
#include <functional>
#include <iostream>
#include <map>
#include <tuple>
#include <vector>
using namespace std;
using C = array<int, 12>;
int cnt = 0;
struct Sign {
  C p{}, q{};
  int r;
};
vector<Sign> forms(int m, int b, int e) {
  vector<Sign> L;
  int n = m + e;
  Sign t{};
  t.p[n - 1] = t.q[n - 1] = 1;
  function<void(int, int, int)> rec = [&](int h, int k, int r) {
    if (h == n - 1) {
      if (!k && r > 0) {
        t.r = r;
        L.push_back(t);
      }
      return;
    }
    int mx = k - (n - 2 - h) * 2 + __builtin_popcount(b >> (h + 1));
    bool one = b >> h & 1;
    if (one)
      mx = min(1, mx);
    for (int a = one ? 1 : 2; a <= mx; a++)
      for (int x = 0; x <= a; x++) {
        t.p[h] = x;
        t.q[h] = a - x;
        rec(h + 1, k - a, r + 2 * x - a);
      }
  };
  rec(0, 11, 0);
  return L;
}
map<tuple<int, int, int>, vector<Sign>> T;
int main() {
  int idx, m, b, e;
  while (cin >> idx >> m >> b >> e) {
    int n = m + e;
    C y{};
    for (int h = 0; h < n; h++)
      cin >> y[h];
    auto key = make_tuple(m, b, e);
    if (!T.count(key))
      T[key] = forms(m, b, e);
    int sz[7]{}, u[7][80], v[7][80];
    for (int i = 0; i < n; i++)
      for (int j = 0; j < i; j++) {
        int d = abs(y[i] - y[j]);
        d = min(d, 13 - d);
        u[d][sz[d]] = i;
        v[d][sz[d]++] = j;
      }
    bool blocked = false;
    for (int d = 1; d <= 6; d++)
      if (!sz[d])
        blocked = true;
    if (blocked)
      continue;
    int order[6] = {1, 2, 3, 4, 5, 6};
    sort(order, order + 6, [&](int a, int b) { return sz[a] < sz[b]; });
    for (auto &t : T.at(key)) {
      auto &p = t.p;
      auto &q = t.q;
      bool ok = true;
      for (int d : order) {
        int z = 0;
        for (int l = 0; l < sz[d]; l++) {
          int i = u[d][l], j = v[d][l];
          z += p[i] * p[j] - q[i] * q[j];
        }
        if (z != t.r) {
          ok = false;
          break;
        }
      }
      if (!ok)
        continue;
      cout << idx << " " << m << " " << b << " " << e << " " << t.r;
      for (int h = 0; h < n; h++)
        cout << " " << y[h] << " " << p[h] << " " << q[h];
      cout << "\n";
      cnt++;
    }
  }
  cerr << cnt << endl;
}
