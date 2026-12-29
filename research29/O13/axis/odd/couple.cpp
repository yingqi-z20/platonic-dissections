#define main record_bins_main
#include "prime.cpp"
#undef main
#include <array>
#include <cassert>
#include <fstream>
#include <map>
#include <numeric>
#include <vector>
using V = array<int, 12>;
using W = array<int, 2>;
bool admits(V f) {
  int u = 0, v = 0, l = 0, s = 0, p = 0, q = 0, mx = 0, mn = 0, ct = 0;
  for (int k = 1; k < n; ++k)
    if (f[k]) {
      int z = f[k];
      ct++;
      mn = min(mn, z);
      mx = max(mx, z);
      if (t[k] >= 2)
        u += z;
      if (t[k] >= 4)
        v += z;
      if (t[k] == 3) {
        l += min(z, 0);
        s += max(z, 0);
      }
      if (t[k] == 1 || t[k] == 5) {
        p += min(z, 0);
        q += max(z, 0);
      }
    }
  if (!ct)
    return true;
  if (ct == 2 && mn + mx == 0)
    return false;
  if (d == e)
    return u + p < 0 && u + q > 0;
  return min(u + p, v + l) < 0 && max(u + q, v + s) > 0;
}
V norm(V f) {
  int g = 0, sign = 1;
  f[0] = 0;
  for (int x : f) {
    if (x && !g)
      sign = x > 0 ? 1 : -1;
    g = gcd(x, g);
  }
  if (g)
    for (int &x : f)
      x /= g * sign;
  return f;
}
void make(map<V, W> &L, int c) {
  int dst = c ? 2 * x[e] : x[d] - x[e];
  for (int i = 1; i < n; ++i)
    for (int j = 0; j < n; ++j)
      for (int l = 0; l < n; ++l) {
        if ((x[i] + x[j] - x[l] - dst) % 13)
          continue;
        int q = r[i] * (a[j] * a[l] + b[j] * b[l]);
        if (!q)
          continue;
        V f{};
        f[i]++;
        f[j]++;
        f[l]--;
        if (c)
          f[e] -= 2;
        else
          f[d]--, f[e]++;
        f = norm(f);
        if (admits(f))
          L[f][c] += q;
      }
}
bool clash(V f, V g) {
  for (int a = 1; a <= 3; ++a)
    for (int b = -3; b <= 3; ++b)
      if (b && (a == 1 || abs(b) == 1)) {
        V r{};
        for (int i = 1; i < n; ++i)
          r[i] = a * f[i] + b * g[i];
        if (!admits(r))
          return true;
      }
  return false;
}
using U = unsigned long long;
using List = vector<pair<V, W>>;
U link[64];
int cap;
int multiple = 0;
bool walk(const List &L, U pending, W left) {
  if (left[0] <= 0 && left[1] <= 0)
    return true;
  W z{};
  int choice = -1, score = -1;
  for (U w = pending; w; w &= w - 1) {
    int i = __builtin_ctzll(w);
    auto y = L[i].second;
    z[0] += y[0];
    z[1] += y[1];
    int value = __builtin_popcountll(link[i] & pending) * 32 + y[0] + y[1];
    if (value > score) {
      score = value;
      choice = i;
    }
  }
  if (z[0] < left[0] || z[1] < left[1])
    return false;
  assert(choice >= 0);
  if (score < 32)
    return true;
  pending ^= 1ULL << choice;
  auto y = L[choice].second;
  return walk(L, pending & ~link[choice], {left[0] - y[0], left[1] - y[1]}) ||
         walk(L, pending, left);
}
bool valid(int p) {
  map<V, W> L;
  make(L, 0);
  make(L, 1);
  W base = L[V{}];
  L.erase(V{});
  List A(L.begin(), L.end());
  int u = A.size();
  if (u > 63) {
    multiple++;
    return true;
  }
  for (int i = 0; i < u; i++)
    link[i] = 0;
  for (int i = 0; i < u; i++)
    for (int j = 0; j < i; j++)
      if (clash(A[i].first, A[j].first)) {
        link[i] |= 1ULL << j;
        link[j] |= 1ULL << i;
      }
  return walk(A, (1ULL << u) - 1, {p - base[0], p - base[1]});
}
int main(int argc, char **argv) {
  ifstream src(argv[1]);
  int p = atoi(argv[2]), last = -1;
  int count = 0, total = 0;
  int tag, u, v, y;
  string order;
  while (cin >> tag >> u >> v >> y >> d >> e >> order) {
    while (last < tag) {
      src >> id >> m >> n;
      assert(last + 1 == id && src && n <= 12);
      last = id;
      for (int i = 0; i < n; i++) {
        src >> x[i] >> a[i] >> b[i];
        r[i] = a[i] + b[i];
      }
    }
    assert(tag == last && int(order.size()) == n);
    for (int j = 0; j < n; j++)
      t[j] = order[j] - '0';
    total++;
    if (min(v, y) < p || !valid(p))
      continue;
    cout << tag << " " << u << " " << v << " " << y << " " << d << " " << e
         << " " << order << "\n";
    count++;
  }
  cerr << p << " " << total << " " << count << " wide " << multiple << endl;
}
