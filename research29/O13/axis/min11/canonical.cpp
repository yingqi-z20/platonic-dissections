#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using V = array<int, 11>;
using Pol = vector<V>;
using Terms = vector<Pol>;
struct Pair {
  int a, b, i, l;
};
using Bins = vector<vector<Pair>>;
int p, cap, pass;
long long tested = 0, repeat_masks = 0;
long long nodes = 0, big = 0;
int key(int i, int j, int l) {
  int a = min(j, l), b = max(j, l);
  if (a == i)
    return b;
  if (b == i)
    return a;
  return ((a * 13 + b) * 13 + i) + 13;
}
V ex[3000];
int marks[3000];
void fill() {
  for (int i = 1; i < 13; i++)
    for (int j = 1; j < 13; j++)
      for (int l = 1; l < 13; l++) {
        V v{};
        if (i > 1)
          v[i - 2]--;
        if (j > 1)
          v[j - 2]++;
        if (l > 1)
          v[l - 2]++;
        ex[key(i, j, l)] = v;
      }
}
void trim(Pol &W) {
  sort(W.begin(), W.end());
  int n = 0;
  for (int j = 0; j < int(W.size());) {
    int t = j + 1;
    while (t < int(W.size()) && W[t] == W[j])
      ++t;
    if ((t - j) % 2)
      W[n++] = W[j];
    j = t;
  }
  W.resize(n);
}
// Eliminate one angular log variable using a coefficient of size < p.
bool smooth(int x) {
  x = abs(x);
  if (!x)
    return false;
  for (int i = 2; i < p && x > 1; i++)
    while (x % i == 0)
      x /= i;
  return x == 1;
}
bool search(const Terms &T, int best) {
  ++nodes;
  if (best < 0)
    return true;
  if (--pass < 0)
    return true;
  const auto &A = T[best];
  for (int j = 1; j < int(A.size()); j++) {
    V f{};
    int h = -1;
    for (int q = 0; q < 11; q++) {
      f[q] = A[0][q] - A[j][q];
      if (f[q] && (h < 0 || abs(f[q]) < abs(f[h])))
        h = q;
    }
    assert(h >= 0);
    int g = 0;
    for (int v : f)
      g = gcd(v, g);
    if (g > 1) {
      int small = 1;
      for (int i = 2; i < p; i++)
        while (g % i == 0) {
          small *= i;
          g /= i;
        }
      for (int &v : f)
        v /= small;
    }
    bool lattice = false;
    if (abs(f[h]) >= p) {
      h = -1;
      for (int q = 0; q < 11; q++)
        if (smooth(f[q]) && (h < 0 || abs(f[h]) > abs(f[q])))
          h = q;
      if (h < 0) {
        lattice = true;
        h = 0;
        for (int q = 1; q < 11; q++)
          if (abs(f[q]) > abs(f[h]))
            h = q;
        assert(f[h]);
      }
    }
    Terms L;
    int w = -1;
    bool ok = true;
    for (const Pol &F : T) {
      Pol C;
      C.reserve(F.size());
      for (V x : F) {
        for (int q = 0; q < 11; q++)
          x[q] -= F[0][q];
        int c = x[h];
        int m = f[h];
        if (lattice) {
          // x and x+c*f have the same value. This also applies to a nonunit
          // pivot.
          c = x[h] / f[h];
          m = 1;
        }
        for (int q = 0; q < 11; q++) {
          long long y = 1LL * x[q] * m - 1LL * c * f[q];
          if (abs(y) > 10000000) {
            ++big;
            return true;
          }
          x[q] = int(y);
        }
        C.push_back(x);
      }
      trim(C);
      int sz = C.size();
      if (!sz)
        continue;
      if (sz % 2 && sz < p) {
        ok = false;
        break;
      }
      if (!(sz % 2) && sz < 2 * p && (w < 0 || C.size() < L[w].size()))
        w = L.size();
      L.push_back(std::move(C));
    }
    if (ok) {
      int common = 0;
      for (auto &C : L) {
        if (common == 1)
          break;
        for (V x : C) {
          if (common == 1)
            break;
          for (int v : x) {
            common = gcd(common, v);
            if (common == 1)
              break;
          }
        }
      }
      if (common > 1) {
        int small = 1;
        for (int i = 2; i < p; i++)
          while (common % i == 0) {
            small *= i;
            common /= i;
          }
        if (small > 1)
          for (auto &C : L)
            for (auto &x : C)
              for (int &v : x)
                v /= small;
      }
      if (search(L, w))
        return true;
    }
  }
  return false;
}
int tick = 0, buf[2000];
bool check(const Bins &B, int mask, bool rev) {
  Terms T;
  int w = -1;
  for (auto &M : B) {
    int n = 0;
    tick += 4;
    for (auto &t : M) {
      int u = (((mask >> t.i) ^ (mask >> t.l) ^ rev) & 1) ? t.b : t.a;
      assert(u > 0 && u < 3000 && n < 2000);
      int &v = marks[u];
      if (v < tick) {
        buf[n++] = u;
        v = tick;
      }
      v ^= 1;
    }
    Pol Y;
    for (int j = 0; j < n; j++)
      if (marks[buf[j]] != tick)
        Y.push_back(ex[buf[j]]);
    if (!Y.size())
      continue;
    if (Y.size() % 2 && int(Y.size()) < p)
      return false;
    if (!(Y.size() % 2) && int(Y.size()) < 2 * p &&
        (w < 0 || Y.size() < T[w].size()))
      w = T.size();
    T.push_back(std::move(Y));
  }
  pass = cap;
  return search(T, w);
}
int main(int argc, char **argv) {
  fill();
  p = atoi(argv[1]);
  cap = atoi(argv[2]);
  int idx, n, nt = 0, ll = 0;
  while (cin >> idx >> n) {
    assert(idx == nt && n >= 1 && n <= 11);
    int eps[13];
    V h[13]{};
    for (int i = 0; i < 13; i++) {
      cin >> eps[i];
      for (int j = 0; j < n; j++) {
        cin >> h[i][j];
        assert(abs(h[i][j]) <= 10000000);
      }
    }
    assert(cin);
    map<V, vector<Pair>> H;
    for (int i = 2; i < 13; i++)
      for (int j = 0; j < 13; j++)
        for (int l = 0; l < 13; l++)
          if (eps[j] == eps[l] && (j >= 2 || l >= 2)) {
            V r{};
            for (int q = 0; q < n; q++)
              r[q] = h[i][q] + h[j][q] - h[l][q];
            int a = max(j, 1), b = max(l, 1);
            H[r].push_back({key(i, a, b), key(a, i, b), i, b});
          }
    Bins B;
    for (auto &[r, F] : H)
      B.push_back(F);
    sort(B.begin(), B.end(), [](auto &a, auto &b) {
      return a.size() % 2 != b.size() % 2 ? a.size() % 2 > b.size() % 2
                                          : a.size() < b.size();
    });
    tick = 0;
    std::fill(marks, marks + 3000, 0);
    int count = 0;
    // Equal-height terms within one epsilon group can be relabelled.
    // Require their transverse determinant bits to be nondecreasing.
    int block = 0;
    for (int i = 3; i < 13; i++)
      if (eps[i] == eps[i - 1] && h[i] == h[i - 1])
        block |= 1 << (i - 3);
    for (int g = 0; g < 4096; g++) {
      if (block & g & ~(g >> 1)) {
        ++repeat_masks;
        continue;
      }
      ++tested;
      if (check(B, (g & 2047) << 2, g >> 11)) {
        cout << idx << " " << g << " " << pass << "\n";
        count++;
      }
    }
    ll += count;
    ++nt;
    if (!(nt % 10))
      cerr << nt << " " << ll << " " << nodes << " " << big << " "
           << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  assert(tested + repeat_masks == 4096LL * nt);
  cerr << "masks " << tested << " omitted " << repeat_masks << endl;
  cerr << nt << " " << ll << " " << nodes << " " << big << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
