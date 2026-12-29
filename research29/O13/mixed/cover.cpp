#include "difference.hpp"
using namespace panel;
struct Cover {
  static int idx(int i, int j) { return i * 24 + j; }
  vector<U> sets[144];
  int card[144] = {};
  vector<Data> Wd;
  int n = 0;
  Cover(int maxSize) {
    for (auto &v : sets)
      v.assign((maxSize + 63) / 64, 0);
  }
  template <class Func> void each(const Data &z, Func func) {
    for (int i = 0; i < 6; i++)
      for (W x = z[i]; x; x &= x - 1)
        func(idx(i, top(x)));
  }
  void add(const Data &z) {
    each(z, [&](int j) {
      sets[j][n / 64] |= bit(n % 64);
      card[j]++;
    });
    Wd.push_back(z);
    n++;
  }
  bool test(const Data &z) {
    if (!n)
      return false;
    int piv[5]{144, 144, 144, 144, 144};
    int c[5]{n + 1, n + 1, n + 1, n + 1, n + 1};
    each(z, [&](int j) {
      int k = card[j];
      for (int r = 0; r < 5; r++)
        if (k < c[r]) {
          swap(k, c[r]);
          swap(j, piv[r]);
        }
    });
    if (!c[0])
      return false;
    assert(piv[4] != 144);
    int m = (n + 63) / 64;
    for (int j = 0; j < m; j++) {
      U x = sets[piv[0]][j] & sets[piv[1]][j] & sets[piv[2]][j];
      if (x)
        x &= sets[piv[3]][j] & sets[piv[4]][j];
      for (; x; x &= x - 1)
        if (fits(z, Wd[64 * j + top(x)]))
          return true;
    }
    return false;
  }
  bool dominated(const Data &z, bool exchange) {
    for (int i = 0; i <= int(exchange); i++) {
      Data d = i ? swapBC(z) : z;
      for (int k = 0; k < 48; k++)
        if (test(twist(d, k)))
          return true;
    }
    return false;
  }
};
int main(int argc, char **argv) {
  setup(atoi(argv[1]));
  Data d;
  Tern t;
  vector<pair<Data, Tern>> v;
  int w;
  while (cin >> t[0]) {
    cin >> t[1] >> t[2];
    for (auto &x : d)
      cin >> x;
    cin >> w;
    assert(cin && valid(d, t) && w == weight(d));
    v.emplace_back(d, t);
  }
  assert(cin.eof());
  sort(v.begin(), v.end(),
       [](auto &a, auto &b) { return weight(a.first) > weight(b.first); });
  Cover p(v.size());
  Inventory tab;
  for (auto [z, s] : v)
    if (!p.dominated(z, pop(s[1]) == pop(s[2]))) {
      p.add(z);
      tab.tab.emplace(z, s);
    }
  cerr << "total " << v.size() << " max " << p.n << " time "
       << double(clock()) / CLOCKS_PER_SEC << endl;
  tab.output();
  return 0;
}
