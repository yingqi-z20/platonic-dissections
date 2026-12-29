#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using B = array<int, 13>;
using D = array<int, 6>;
using T = pair<B, B>;
D diff(const B &b) {
  D d{};
  for (int i = 0; i < 13; ++i)
    if (b[i])
      for (int j = 1; j <= 6; ++j)
        d[j - 1] += b[i] * b[(i + j) % 13];
  return d;
}
template <typename Func> void scan(int n, Func f) {
  B b{};
  auto dfs = [&](auto &&rec, int j, int s) -> void {
    if (!s) {
      f(b);
      return;
    }
    for (int i = j; i < 13; ++i) {
      ++b[i];
      rec(rec, i, s - 1);
      --b[i];
    }
  };
  ++b[0];
  dfs(dfs, 0, n - 1);
}
bool best(const B &b) {
  for (int v = 2; v <= 12; ++v) {
    for (int i = 1; i < 13; ++i) {
      if (b[i] < b[i * v % 13])
        return false;
      if (b[i] > b[i * v % 13])
        break;
    }
  }
  return true;
}
bool both(const B &b, const B &a) {
  for (int v = 2; v <= 12; ++v) {
    int i = 1;
    while (i < 13 && b[i] == b[i * v % 13])
      ++i;
    if (i < 13) {
      assert(b[i] > b[i * v % 13]);
      continue;
    }
    for (i = 1; i < 13; ++i) {
      if (a[i] < a[i * v % 13])
        return false;
      if (a[i] > a[i * v % 13])
        break;
    }
  }
  return true;
}
int main() {
  for (int m = 7; m <= 12; ++m) {
    int n = 13 - m, r = m - n, tot[2] = {};
    map<D, vector<B>> W;
    scan(n, [&](const B &b) {
      D d = diff(b);
      for (auto x : d)
        assert(x < 13);
      W[d].push_back(b);
    });
    scan(m, [&](const B &b) {
      if (!best(b) || b[0] == m)
        return;
      D d = diff(b), e = d;
      for (auto &x : e)
        x %= 13;
      for (int j = 0; j < 2; ++j) {
        if (j)
          for (int k = 0; k < 6; ++k)
            e[k] = d[k] - r;
        auto it = W.find(e);
        if (it == W.end())
          continue;
        for (auto &a : it->second) {
          if (!both(b, a))
            continue;
          ++tot[j];
          cout << j << " " << m;
          for (auto x : b)
            cout << " " << x;
          for (auto x : a)
            cout << " " << x;
          cout << "\n";
        }
      }
    });
    cerr << m << " " << tot[0] << " " << tot[1] << endl;
  }
}
