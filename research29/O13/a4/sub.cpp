#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
using namespace std;
using R = array<long long, 6>;
using E = array<R, 6>;
struct Space {
  E rows{};
  int k = 6;
  R project(R a) const {
    long long d = 1;
    for (int i = 0; i < 6; i++)
      if (a[i] && rows[i][i])
        d = d / gcd(d, rows[i][i]) * rows[i][i];
    R b = a;
    for (auto &x : b)
      x *= d;
    for (int i = 0; i < 6; i++)
      if (b[i] && rows[i][i]) {
        assert(b[i] % rows[i][i] == 0);
        auto x = b[i] / rows[i][i];
        for (int j = i; j < 6; j++)
          b[j] -= x * rows[i][j];
      }
    return b;
  }
  bool valid() const {
    for (int i : {0, 3, 6}) {
      bool ok = false;
      for (int j = 0; j < 3; j++) {
        R a = {};
        if (i != 3)
          a[j] = 1;
        if (i != 0)
          a[j + 3] = -1;
        if (project(a) != R{}) {
          ok = true;
          break;
        }
      }
      if (!ok)
        return false;
    }
    return true;
  }
  static void trim(R &x) {
    long long d = 0;
    int s = 0;
    for (auto a : x)
      if (a) {
        d = gcd(d, a);
        if (!s)
          s = a > 0 ? 1 : -1;
      }
    assert(d);
    for (long long &z : x)
      z /= d * s;
  }
  Space add(R c) const {
    int r = 0;
    while (!c[r])
      r++;
    Space s = *this;
    assert(!rows[r][r]);
    trim(c);
    for (int i = 0; i < r; i++)
      if (s.rows[i][r]) {
        auto &w = s.rows[i];
        auto m = w[r];
        for (int j = 0; j < 6; j++)
          w[j] = w[j] * c[r] - c[j] * m;
        trim(w);
      }
    s.rows[r] = c;
    --s.k;
    return s;
  }
};
#include <vector>
vector<vector<pair<R, long long>>> M;
set<E> seen;
int nlev[7], cases = 0;
vector<Space> lefts;
void go(const Space &s) {
  if (s.k == 0 || !seen.insert(s.rows).second || !s.valid())
    return;
  vector<R> best;
  bool ok = true;
  for (auto &P : M) {
    map<R, long long> f;
    // Equal frequency on the whole subspace means equal pairings on all its
    // free coordinates.
    long long d = 1;
    for (int i = 0; i < 6; i++)
      if (s.rows[i][i])
        d = d / gcd(d, s.rows[i][i]) * s.rows[i][i];
    for (auto [x, w] : P) {
      R y = x;
      for (auto &z : y)
        z *= d;
      for (int i = 0; i < 6; i++)
        if (y[i] && s.rows[i][i]) {
          assert(y[i] % s.rows[i][i] == 0);
          long long m = y[i] / s.rows[i][i];
          for (int j = i; j < 6; j++)
            y[j] -= m * s.rows[i][j];
        }
      f[y] += w;
    }
    for (auto &[x, w] : f)
      if (w) {
        ok = false;
        vector<R> cut;
        for (auto &[y, v] : f)
          if (v * w < 0) {
            R g = x;
            for (int j = 0; j < 6; j++)
              g[j] -= y[j];
            Space::trim(g);
            cut.push_back(g);
          }
        if (cut.empty())
          return;
        if (best.empty() || cut.size() < best.size())
          best = std::move(cut);
      }
  }
  if (ok) {
    lefts.push_back(s);
    return;
  }
  for (auto a : best)
    go(s.add(a));
}
#include <fstream>
int main(int argc, char **argv) {
  ifstream f;
  if (argc == 2) {
    f.open(argv[1]);
    assert(f.is_open());
  }
  map<int, vector<Space>> starts;
  int a;
  while (f >> a) {
    Space t;
    f >> t.k;
    for (int i = 0; i < 6 - t.k; i++) {
      R u;
      for (long long &x : u)
        f >> x;
      int j = 0;
      while (!u[j])
        j++;
      t.rows[j] = u;
    }
    starts[a].push_back(t);
  }
  int i, n;
  while (cin >> i >> n) {
    M.clear();
    M.resize(n);
    seen.clear();
    lefts.clear();
    for (auto &P : M) {
      int m;
      cin >> m;
      P.resize(m);
      for (auto &[a, c] : P) {
        cin >> c;
        for (auto &x : a)
          cin >> x;
      }
    }
    if (argc == 1)
      go(Space{});
    else
      for (auto &s : starts.at(i))
        go(s);
    sort(lefts.begin(), lefts.end(),
         [](const Space &a, const Space &b) { return a.k > b.k; });
    vector<Space> V;
    for (auto &s : lefts) {
      bool skip = false;
      for (auto &t : V) {
        bool sub = true;
        for (auto &r : t.rows)
          if (s.project(r) != R{}) {
            sub = false;
            break;
          }
        if (sub) {
          skip = true;
          break;
        }
      }
      if (skip)
        continue;
      V.push_back(s);
      nlev[s.k]++;
      cout << i << " " << s.k;
      for (auto &r : s.rows)
        if (r != R{})
          for (auto x : r)
            cout << " " << x;
      cout << "\n";
    }
    cases += !V.empty();
    cerr << i << " " << seen.size() << " " << lefts.size() << " " << V.size()
         << " " << cases << " " << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  for (int j = 1; j <= 6; j++)
    cerr << j << "=" << nlev[j] << " ";
  cerr << endl;
}
