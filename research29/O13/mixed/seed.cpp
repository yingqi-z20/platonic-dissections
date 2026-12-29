#include "consistency.hpp"
#include <ctime>
#include <fstream>
using Info = array<U, 6>;
struct Checker {
  vector<Patterns> tests;
  int n = 0;
  map<Info, vector<uint64_t>> cache;
  Checker(const string &file) {
    ifstream in(file);
    assert(in);
    unsigned long long a, b, c;
    while (in >> a >> b >> c) {
      Seq s{a, b, c};
      for (U x : s)
        assert(!(x & ~ALL));
      tests.emplace_back(Table(s));
    }
    assert(in.eof());
    n = tests.size();
    assert(n);
  }
  bool can(const Patterns &p, const Info &data) const {
    U maybe = 0, must = 0;
    for (int i = 0; i < 3; i++) {
      if (data[i + 3] & ~data[i])
        return false;
      for (U x = data[i]; x; x &= x - 1)
        maybe |= bit(p.c[i][top(x)]);
      for (U x = data[i + 3]; x; x &= x - 1) {
        U a = bit(p.c[i][top(x)]);
        if (a & must)
          return false;
        must |= a;
      }
    }
    for (U x : p.states)
      if (!(x & ~maybe) && !(must & ~x))
        return true;
    return false;
  }
  const vector<uint64_t> &get(const Info &x) {
    auto [it, added] = cache.try_emplace(x);
    if (added) {
      auto &w = it->second;
      w.resize((n + 63) / 64);
      for (int i = 0; i < n; i++)
        if (can(tests[i], x))
          w[i / 64] |= uint64_t(1) << (i % 64);
    }
    return it->second;
  }
  vector<int> first(const Problem &b) {
    vector<uint64_t> active((n + 63) / 64, ~uint64_t(0));
    assert(pop(b.apex[2]) == 4 && pop(b.apex[0]) == 4 && (b.apex[0] & 1));
    Seq req{1, 0, b.apex[2]};
    for (int i : {0, 2}) {
      int h = top(req[i]);
      for (int j = 0; j < 3; j++)
        if (i != j) {
          F q = b.d[i][j][h];
          Seq pool = b.pool(q);
          Info m{pool[0], pool[1], pool[2]};
          for (int a : {0, 2})
            for (U z = req[a]; z; z &= z - 1)
              for (int k = 0; k < 3; k++)
                if (a != k && b.d[a][k][top(z)] == q)
                  m[3 + k] |= bit(top(z));
          auto &y = get(m);
          bool any = false;
          for (size_t w = 0; w < y.size(); w++) {
            active[w] &= y[w];
            if (active[w])
              any = true;
          }
          if (!any)
            return {};
        }
    }
    vector<int> good;
    for (size_t j = 0; j < active.size(); j++)
      for (uint64_t x = active[j]; x; x &= x - 1)
        good.push_back(64 * j + top(x));
    return good;
  }
};
int main(int argc, char **argv) {
  init();
  assert(pop(ALL) == 24);
  Checker ch(argv[1]);
  int ac = atoi(argv[2]);
  assert(ac == -1 || ac == 2);
  int id, k, n = 0, l = 0;
  long long kept = 0;
  while (cin >> id >> k) {
    T t{};
    assert(k > 0 && k <= dim);
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int &x : v[j])
          cin >> x;
    int count;
    cin >> count;
    assert(cin && count == -1);
    n++;
    Problem b(t, ac);
    auto good = ch.first(b);
    if (good.empty())
      continue;
    l++;
    kept += good.size();
    cout << id << " " << k;
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int x : v[j])
          cout << " " << x;
    cout << " " << good.size();
    for (int i : good)
      cout << " " << i;
    cout << "\n";
  }
  assert(cin.eof());
  cerr << argv[1] << " seed " << ch.cache.size() << " " << n << " "
       << (long long)n * ch.n << " to " << l << " " << kept << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
